"""cut.py out.mp4 [film.mp4] - the making-of: parts 01-10 one after another, the music under them, then the whole film. Every part is a run of pictures in making/out"""
import sys,os,subprocess,json,glob
M='/home/user/bird-world/v2/making/';PART=[('m01',0,407),('m03',0,287),('m04',0,239),('m05',0,239),('m10',0,335),('m06',0,239),('m07',0,239),('m08',0,191),('m09',0,119)]
def main(out,film=None,size=None):
    L=[M+f'out/{p}/{f:04d}.jpg' for p,a,b in PART for f in range(a,b+1)];miss=[q for q in L if not os.path.exists(q)]
    if miss: print('MISSING',len(miss),miss[0][-13:],miss[-1][-13:]);sys.exit(1)
    if film: w,h=map(int,subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height','-of','csv=p=0',film],capture_output=True,text=True).stdout.strip().split(','))
    else: w,h=1920,1080
    t=out[:-4]+'_list.txt';open(t,'w').write(''.join(f"file '{q}'\nduration {1/24:.8f}\n" for q in L));a=M+'out/making.wav';p=out[:-4]+'_a.mp4'
    subprocess.run(['ffmpeg','-v','error','-y','-r','24','-f','concat','-safe','0','-i',t]+(['-i',a] if os.path.exists(a) else ['-f','lavfi','-i','anullsrc=r=48000:cl=stereo'])+['-vf',f'fps=24,scale={w}:{h}:flags=lanczos,format=yuv420p','-t',f'{len(L)/24:.4f}','-c:v','libx264','-crf','16','-preset','slow','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-ar','48000','-movflags','+faststart',p],check=True);print('front',len(L)/24,'s')
    if not film: os.replace(p,out);return
    c=out[:-4]+'_c.txt';open(c,'w').write(f"file '{p}'\nfile '{film}'\n");subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',c,'-c','copy','-movflags','+faststart',out],check=True)
main(*sys.argv[1:3])
