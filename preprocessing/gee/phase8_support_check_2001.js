// Germany, Phase 8. Run in a new Earth Engine Code Editor tab.
// One export for the 2001 pilot. Each row is a state/month/grid-cell pair.
var states = ee.FeatureCollection('FAO/GAUL/2015/level1')
  .filter(ee.Filter.eq('ADM0_NAME', 'Germany'));
var climate = ee.ImageCollection('ECMWF/ERA5_LAND/MONTHLY_AGGR')
  .filterDate('2001-01-01', '2002-01-01')
  .select(['temperature_2m', 'total_precipitation_sum', 'volumetric_soil_water_layer_1']);
var january = ee.Image(climate.filterDate('2001-01-01', '2001-02-01').first());
var grid = january.select(0).projection();

function commonValid(image) {
  return image.mask().reduce(ee.Reducer.min()).gt(0).unmask(0);
}
var area = ee.Image.pixelArea().updateMask(commonValid(january)).rename('fixed_area_m2');
var xy = ee.Image.pixelLonLat().reproject(grid);

// A cell ID stores the latitude index in the hundreds and longitude in the units.
// This encoding is specific to Germany. System 51 centres have a 0.5-degree offset.
function cellId(shift) {
  var index = xy.add(shift).floor().toInt();
  return index.select('latitude').multiply(100).add(index.select('longitude'));
}
var pair = cellId(0.5).multiply(10000).add(cellId(0)).toInt().rename('pair');
var stateList = states.toList(states.size());

function monthRows(month) {
  var start = ee.Date.fromYMD(2001, month, 1);
  var im = ee.Image(climate.filterDate(start, start.advance(1, 'month')).first());
  var validArea = area.multiply(commonValid(im)).rename('valid_area_m2');
  // Missing climate contributes zero area and zero numerator. Fixed area stays visible.
  var temp = im.select(0).subtract(273.15).unmask(0);
  var precip = im.select(1).multiply(1000).unmask(0);
  var sm = im.select(2).unmask(0);
  var values = area.addBands(validArea)
    .addBands(validArea.multiply(temp).rename('temp_area'))
    .addBands(validArea.multiply(precip).rename('precip_area'))
    .addBands(validArea.multiply(sm).rename('sm_area'));
  var reducer = ee.Reducer.sum().forEachBand(values).group({groupField: 5, groupName: 'pair'});
  var image = values.addBands(pair);
  return ee.FeatureCollection(ee.List(stateList.map(function(obj) {
    var state = ee.Feature(obj);
    var totals = image.reduceRegion({
      reducer: reducer, geometry: state.geometry(), crs: grid, tileScale: 4, maxPixels: 1e8
    });
    return ee.List(totals.get('groups')).map(function(row) {
      row = ee.Dictionary(row);
      var id = ee.Number(row.get('pair'));
      var s5 = id.divide(10000).floor();
      var s51 = id.mod(10000);
      return ee.Feature(null, row).set({
        year: 2001, month: month, adm1: state.get('ADM1_NAME'),
        lat5: s5.divide(100).floor(), lon5: s5.mod(100),
        lat51: s51.divide(100).floor().add(0.5), lon51: s51.mod(100).add(0.5)
      });
    });
  })).flatten());
}

var rows = ee.FeatureCollection(ee.List.sequence(1, 12).map(monthRows)).flatten();
Export.table.toDrive({
  collection: rows, description: 'phase8_support_check_2001',
  folder: 'Germany_PHASE8_fixed_support', fileFormat: 'CSV',
  selectors: ['year','month','adm1','lat5','lon5','lat51','lon51',
              'fixed_area_m2','valid_area_m2','temp_area','precip_area','sm_area']
});
