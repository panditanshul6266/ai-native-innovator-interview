"""Render timed overlays on the supplied avatar video using FFmpeg."""
import argparse,subprocess,shutil,urllib.request
from pathlib import Path
URL='https://getexpontential.com/files/1776596708717-stacks_vid_2_1080p_1x1_compressed.mp4'
ROOT=Path(__file__).resolve().parent
def main():
    a=argparse.ArgumentParser(); a.add_argument('--input',default=str(ROOT/'data/avatar.mp4')); a.add_argument('--output',default=str(ROOT/'data/finished.mp4')); args=a.parse_args()
    src=Path(args.input); src.parent.mkdir(parents=True,exist_ok=True)
    if not src.exists(): urllib.request.urlretrieve(URL,src)
    ff=shutil.which('ffmpeg')
    if not ff: raise SystemExit('Install FFmpeg and add it to PATH.')
    # Timings are editable in timeline.json. Captions are burned into the original footage.
    import json
    cues=json.loads((ROOT/'timeline.json').read_text(encoding='utf-8'))
    filters=["scale=1080:1080:force_original_aspect_ratio=decrease","pad=1920:1080:(ow-iw)/2:(oh-ih)/2:color=0x111827"]
    for cue in cues:
        text=cue['text'].replace('\\','').replace(':',' ').replace("'","").replace('%','').replace(',',' ')
        filters.append("drawtext=fontfile='C\\:/Windows/Fonts/arial.ttf':text='"+text+"':fontsize=44:fontcolor=white:box=1:boxcolor=0x16324f@0.92:boxborderw=20:x=(w-tw)/2:y=h-130:enable='between(t,"+str(cue['start'])+","+str(cue['end'])+")'")
    subprocess.run([ff,'-y','-i',str(src),'-vf',','.join(filters),'-c:v','libx264','-preset','fast','-crf','22','-c:a','copy',args.output],check=True)
if __name__=='__main__': main()
