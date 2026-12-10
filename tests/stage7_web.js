window.addEventListener('load',function(){setTimeout(function(){
try{
function assert(ok,msg){if(!ok)throw Error(msg)}
assert(map.getSize().x>0 && map.getSize().y>0,'viewport '+map.getSize());
assert(layers.wards.getLayers().length===369 && layers.stations.getLayers().length===88,'scope');
assert(layers.wards.getLayers()[0].getPopup().getContent().includes('Unresolved'),'ward details');
assert(layers.stations.getLayers()[0].getPopup().getContent().includes('Transfer stops'),'station details');
for(let key of ['population','weighted_A','underserved_pct']){
 el('metric').value=key;el('metric').dispatchEvent(new Event('change'));assert(metric===key,'metric');
}
function toggle(k){let box=document.querySelector('input[value="'+k+'"]');box.click();assert(map.hasLayer(layers[k])===box.checked,k)}
toggle('bus');toggle('stops');toggle('stops');toggle('bus');
const results=[];
for(let i=1;i<=3;i++){
 document.querySelector('[data-scene="'+i+'"]').click();
 let r=data.stats[i-1];
 assert(scene===i && el('stats').innerText.includes(pct(r.coverage_pct)),'panel '+i);
 assert(layers.gain.getLayers().length+layers.remaining.getLayers().length===446,'cell partition');
 let gained=data.cells.features.reduce((n,f)=>n+(i>1&&f.properties[i===2?'heuristic':'optimized']?f.properties.population:0),0);
 assert(Math.abs(gained-Number(r.gain))<.001,'gain');
 toggle('candidates');assert(layers.candidates.getLayers().length===36,'candidates');toggle('candidates');
 if(i>1){
 assert(layers.selected.getLayers().length===3 && layers.route.getLayers()[0].feature.properties.route===r.route,'route');
 layers.selected.getLayers()[0].openPopup();assert(document.querySelector('.leaflet-popup-content').innerText.includes(r.route),'popup');map.closePopup()
 }
 results.push([r.route,gained.toFixed(2),layers.gain.getLayers().length].join('/'))
}
el('fit').click();
document.querySelector('[data-scene="0"]').click();
assert(!map.hasLayer(layers.selected)&&map.hasLayer(layers.wards),'reset');
setTimeout(()=>{try{assert(!performance.getEntriesByType('resource').some(e=>/^https?:/.test(e.name)),'network');assert(document.querySelector('.leaflet-overlay-pane canvas').width>0,'canvas');document.title='PASS '+results.join(' | ')}catch(e){document.title='FAIL '+e}},400);
}catch(e){document.title='FAIL '+e.message+' '+e.stack}
},300)})
