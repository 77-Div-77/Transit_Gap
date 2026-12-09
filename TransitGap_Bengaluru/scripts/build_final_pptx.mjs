import fs from 'node:fs/promises';
import path from 'node:path';
import { Presentation, PresentationFile } from '@oai/artifact-tool';

const deck = Presentation.create({slideSize:{width:1280,height:720}});
const rows = JSON.parse(await fs.readFile('presentation/final/slides.json','utf8'));
const navy='#102D3D',teal='#14877D',muted='#446072',paper='#F8FAFB';
function text(slide,name,value,left,top,width,height,style) {
  const shape=slide.shapes.add({name,geometry:'textbox',position:{left,top,width,height}});
  shape.text=value;
  shape.text.style={typeface:'Aptos',color:navy,insets:{left:0,right:0,top:0,bottom:0},...style};
}
function rect(slide,name,fill,left,top,width,height) {
  slide.shapes.add({name,geometry:'rect',position:{left,top,width,height},fill,line:{fill:'none'}});
}
for (const row of rows) {
  const slide=deck.slides.add();
  slide.background.fill=paper;
  rect(slide,'Header line',teal,0,0,1280,7);
  text(slide,'Section',row.subtitle.toUpperCase(),50,33,1160,26,{fontSize:16,bold:true,color:teal});
  text(slide,'Title',row.title,50,75,1170,100,{fontSize:row.i===1?65:46,bold:true});
  if (row.img) {
    const bytes=await fs.readFile(row.img);
    slide.images.add({blob:bytes,contentType:'image/png',alt:row.title,fit:'contain',position:{left:502,top:166,width:730,height:411}});
    row.body.forEach((line,i)=>{
      rect(slide,'Bullet accent '+i,teal,50,200+i*66,5,36);
      text(slide,'Key point '+i,line,67,196+i*66,417,58,{fontSize:21,bold:i===0});
    });
  } else {
    const width=550;
    row.body.forEach((line,i)=>{
      const x=50+(i%2)*590,y=176+Math.floor(i/2)*(row.body.length>4?150:171);
      rect(slide,'Panel '+i,'#E8F2F3',x,y,width,141);
      text(slide,'Key point '+i,line,x+24,y+37,width-48,85,{fontSize:27,bold:true});
    });
  }
  text(slide,'Credit','TransitGap Bengaluru  ·  GBA · OSM contributors · WorldPop 2025 · BMTC and BMRCL feeds · 9 Dec 2026',50,670,1140,25,{fontSize:15,color:muted});
  text(slide,'Slide number',String(row.i).padStart(2,'0'),1180,667,55,25,{fontSize:15,bold:true,color:teal,alignment:'right'});
  slide.speakerNotes.text=[`Time ${row.t} seconds`,`Main point • ${row.subtitle}`,`Script • ${row.script}`,`Technical detail • ${row.technical}`,`Transition • ${row.transition}`].join('\n\n');
}
const file=await PresentationFile.exportPptx(deck);
await file.save('presentation/final/TransitGap_Bengaluru.pptx');
