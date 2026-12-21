"""Build a 1080p motion-graphics edit from the original avatar and timed transcript."""
import json,subprocess,sys,shutil, textwrap
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def stamp(t):
    n=round(max(0,t)*100); return f'{n//360000}:{n//6000%60:02}:{n//100%60:02}.{n%100:02}'
def clean(s): return s.replace('\\','').replace('{','').replace('}','').strip()
def build(segments):
    lines=[r"""[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Arial,36,&H00F4F4EF,&H000000FF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""]
    def event(layer,a,b,tag,txt):
        if b>a: lines.append(f'Dialogue: {layer},{stamp(a)},{stamp(b)},Default,,0,0,0,,{{{tag}}}{txt}\n')
    def box(a,b,x,y,w,h,color,layer=0):
        event(layer,a,b,rf'\an7\pos({x},{y})\c&H{color}&\p1',f'm 0 0 l {w} 0 {w} {h} 0 {h} 0 0')
    duration=76.10
    box(0,duration,0,0,12,1080,'B8E45B')
    box(0,duration,822,0,18,1080,'B8E45B')
    box(0,duration,66,124,690,2,'66503B')
    event(1,0,duration,r'\pos(66,54)\fs26\b1\c&H B8E45B&'.replace(' ',''),'INNOVATOR STUDIO  /  FIELD NOTES')
    event(1,0,duration,r'\pos(66,1020)\fs22\c&H B7A58D&'.replace(' ',''),'AI NATIVE   /   EXPLAINER SERIES')
    chapters=[
        (0,'The banking comeback'),(10.74,'Bad loans hit a low'),
        (16.96,'Credit demand rises'),(25.86,'Profits and risk'),
        (38.04,'The deposit challenge'),(43.96,'Margins under pressure'),
        (55.86,'Stable deposits matter'),(67.38,'A growth backbone')]
    for i,(a,headline) in enumerate(chapters):
        b=chapters[i+1][0] if i+1<len(chapters) else duration
        title=r'\N'.join(textwrap.wrap(headline,20))
        event(2,a,b,r'\pos(66,175)\fs28\b1\c&HB8E45B&\fad(250,180)',f'{i+1:02}  /  KEY IDEA')
        event(2,a,b,r'\move(66,247,66,225,0,350)\fs60\b1\c&HEFF4F4&\fad(250,180)',title)
        box(a,b,66,590,690,3,'66503B')
        box(a,b,66,590,int(690*(i+1)/len(chapters)),5,'B8E45B',1)
    for s in segments:
        caption=r'\N'.join(textwrap.wrap(clean(s['text']),34))
        event(3,s['start'],s['end'],r'\pos(66,650)\fs33\c&HEFF4F4&\fad(100,100)',caption)
    return ''.join(lines)
def main():
    ff=shutil.which('ffmpeg') or (sys.argv[1] if len(sys.argv)>1 else None)
    if not ff: raise SystemExit('Pass the FFmpeg executable path as the first argument.')
    segments=json.loads((ROOT/'transcript.json').read_text(encoding='utf-8'))
    (ROOT/'edit.ass').write_text(build(segments),encoding='utf-8')
    subprocess.run([ff,'-y','-i','data/avatar.mp4','-vf','pad=1920:1080:840:0:color=0x101D30,ass=edit.ass','-c:v','libx264','-preset','veryfast','-crf','23','-threads','4','-c:a','copy','-movflags','+faststart','data/finished.mp4'],cwd=ROOT,check=True)
if __name__=='__main__': main()
