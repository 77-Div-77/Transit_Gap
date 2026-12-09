import csv,json
from pathlib import Path
p=Path('presentation/final')
rows=[]
for i,r in enumerate(csv.reader((p/'slides.pipe').open(),delimiter='|'),1):
    title,t,page,subtitle,body,script,technical,transition=r
    img=next(Path('maps/final').glob(page+'_*.png')).as_posix() if page!='-' else ''
    rows.append(dict(i=i,title=title,t=int(t),img=img,subtitle=subtitle,body=body.split('~'),script=script,technical=technical,transition=transition))
assert len(rows)==15
total=sum(r['t'] for r in rows)
assert total+120+30<=1200
(p/'slides.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2))
notes=[f'# TransitGap Bengaluru · 15-slide script\n\nSlide time {total//60}:{total%60:02d}. Add a 2:00 demo after slide 12 and 0:30 for handoffs. Total {(total+150)//60}:{(total+150)%60:02d}.\n']
for r in rows:
    notes.append(f"## {r['i']:02} · {r['title']} ({r['t']} seconds)\n\n**Main point** — {r['subtitle']}\n\n"+'\n'.join('- '+b for b in r['body'])+f"\n\n**Say** — {r['script']}\n\n**Technical explanation** — {r['technical']}\n\n**Transition** — {r['transition']}\n\n**Asset** — {r['img'] or 'Editable slide text and figures'}\n")
(p/'SPEAKER_NOTES.md').write_text('\n'.join(notes))
for letter,subset in [('A',rows[:8]),('B',rows[8:])]:
    text=[f'Update exactly slides {subset[0]["i"]}–{subset[-1]["i"]} of our 15-slide TransitGap Bengaluru deck. Use 16:9, white backgrounds with navy #102D3D and teal #14877D. Keep titles, short text and selected real map files below. Preserve earlier cards when updating the second half. Keep the group number editable until confirmed. Upload assets manually. Use only the provided cartography. All figures are modelled and 14 field visits are pending. Add no slides.']
    for r in subset:
        text.append(f'{r["i"]}. {r["title"]}\n'+ '\n'.join('- '+b for b in r['body'])+f'\nAsset — {Path(r["img"]).name if r["img"] else "Editable slide content"}\nSpeaker notes — {r["script"]} {r["technical"]} {r["transition"]} ({r["t"]} s)')
    text.append('Slide 6 uses the real QGIS layout export. If our team supplies 01_qgis_data_integration.png, replace the export with that genuine Desktop capture. For slide 7 use only a genuine 02_qgis_accessibility_analysis.png or retain the named QGIS export. Never synthesize GIS screenshots. Keep a two-minute demo after slide 12.')
    (p/f'GAMMA_{letter}.txt').write_text('\n\n'.join(text)+'\n')
(p/'ASSET_INDEX.md').write_text('# Presentation asset index\n\n'+'\n'.join(f'- Slide {r["i"]} — `{r["img"]}`' for r in rows if r['img'])+'\n\nOpen demo/TransitGap.html after slide 12. The two genuine Desktop capture slots are pending. See docs/DEMO_GUIDE.md.\n')
