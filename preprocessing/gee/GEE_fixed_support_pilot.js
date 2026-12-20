// Phase 8: fixed, outcome-independent ERA5-Land state support.
// Pilot 2001 only; do not access 2025. No MODIS or target-month QA mask.
var START_YEAR = 2001;
var END_YEAR = 2001;
var EXPORT_WEIGHTS = true;
if (START_YEAR < 2001 || END_YEAR > 2024 || END_YEAR < START_YEAR) {
  throw new Error('Development years must be within 2001-2024.');
}
var folder = 'Germany_PHASE8_fixed_support';
var states = ee.FeatureCollection('FAO/GAUL/2015/level1')
  .filter(ee.Filter.eq('ADM0_NAME', 'Germany')).select(['ADM1_NAME']);
var bands = ['temperature_2m', 'total_precipitation_sum',
             'volumetric_soil_water_layer_1'];
var era = ee.ImageCollection('ECMWF/ERA5_LAND/MONTHLY_AGGR').select(bands);
var ref = ee.Image(era.filterDate('2001-01-01','2001-02-01').first());
var proj = ref.select('temperature_2m').projection();
// Fix support before development period, using common reference valid pixels.
var fixedMask = ref.mask().reduce(ee.Reducer.min()).gt(0).unmask(0);
var area = ee.Image.pixelArea().updateMask(fixedMask).rename('fixed_area_m2');
var xy = ee.Image.pixelLonLat().reproject(proj);
var stateList = states.toList(states.size());

// Export static area weights for both native 1-degree forecast grids.
// Assign each ERA5 native pixel by its centre, using nearest forecast cell.
function weightsFor(system) {
  var lat = xy.select('latitude');
  var lon = xy.select('longitude');
  if (system === 5) { lat = lat.add(0.5).floor(); lon = lon.add(0.5).floor(); }
  else { lat = lat.floor(); lon = lon.floor(); }
  var code = lat.multiply(100).add(lon).toInt().rename('cell');
  var image = area.addBands(code);
  var rows = stateList.map(function(obj) {
    var s = ee.Feature(obj);
    var result = image.reduceRegion({
      reducer: ee.Reducer.sum().group({groupField: 1, groupName: 'cell'}),
      geometry: s.geometry(), crs: proj, maxPixels: 1e8, tileScale: 4
    });
    return ee.List(result.get('groups', ee.List([]))).map(function(g) {
      g = ee.Dictionary(g);
      var k = ee.Number(g.get('cell'));
      var a = k.divide(100).floor();
      var b = k.mod(100);
      var offset = system === 5 ? 0 : 0.5;
      return ee.Feature(null, {adm1: s.get('ADM1_NAME'), system: system,
        latitude: a.add(offset), longitude: b.add(offset),
        area_m2: g.get('sum')});
    });
  });
  return ee.FeatureCollection(ee.List(rows).flatten());
}
if (EXPORT_WEIGHTS) {
  Export.table.toDrive({collection: weightsFor(5).merge(weightsFor(51)),
    description: 'phase8_fixed_weights', folder: folder,
    fileNamePrefix: 'phase8_fixed_weights', fileFormat: 'CSV',
    selectors: ['adm1','system','latitude','longitude','area_m2']});
}

// Observed monthly climate on that fixed support, not land-cover-specific.
// Monthly common validity is recorded so changes to support can be detected.
function oneMonth(year, month) {
  var start = ee.Date.fromYMD(year, month, 1);
  var im = ee.Image(era.filterDate(start, start.advance(1,'month')).first());
  var valid = im.mask().reduce(ee.Reducer.min()).gt(0).unmask(0);
  var w = area.updateMask(valid).rename('valid_area_m2');
  var stack = im.select('temperature_2m').subtract(273.15).multiply(w).rename('temp_area')
    .addBands(im.select('total_precipitation_sum').multiply(1000).multiply(w).rename('precip_area'))
    .addBands(im.select('volumetric_soil_water_layer_1').multiply(w).rename('sm_area'))
    .addBands(w).addBands(area);
  return stack.reduceRegions({collection: states, reducer: ee.Reducer.sum(),
    crs: proj, tileScale: 4}).map(function(f) {
      return ee.Feature(null, f.toDictionary()).set({year: year, month: month,
        adm1: f.get('ADM1_NAME')});
    });
}
function oneYear(year) {
  return ee.FeatureCollection(ee.List.sequence(1,12).map(function(m) {
    return oneMonth(year, m);
  })).flatten();
}
for (var y = START_YEAR; y <= END_YEAR; y++) {
  Export.table.toDrive({collection: oneYear(y), description: 'phase8_fixed_climate_' + y,
    folder: folder, fileNamePrefix: 'phase8_fixed_climate_' + y, fileFormat: 'CSV',
    selectors: ['year','month','adm1','temp_area','precip_area','sm_area',
                'valid_area_m2','fixed_area_m2']});
}
print('Number of states', states.size());
print('ERA5 native projection', proj);
