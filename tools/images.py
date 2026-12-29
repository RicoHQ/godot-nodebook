"""Optimise docs images: PNG to WebP, large stills resized, heavy animations to MP4. Writes assets/img + manifest."""
import sys,os,json,subprocess,shutil
from concurrent.futures import ProcessPoolExecutor
from PIL import Image,ImageSequence
Image.MAX_IMAGE_PIXELS=None
SRC,OUT=sys.argv[1],sys.argv[2]
def job(n):
    p=os.path.join(SRC,n);stem,ext=os.path.splitext(n);ext=ext.lower();size=os.path.getsize(p)
    try:
        if ext in('.svg','.webm'):
            shutil.copy(p,os.path.join(OUT,n)); w=h=None
            return n,dict(f=n,k='video' if ext=='.webm' else 'img')
        im=Image.open(p);w,h=im.size;anim=getattr(im,'n_frames',1)>1
        if anim:
            if size<350_000: shutil.copy(p,os.path.join(OUT,n)); return n,dict(f=n,k='img',w=w,h=h,a=1)
            frames=[];dur=0;n_f=im.n_frames
            scale=min(1,1100/w);W,H=int(w*scale)//2*2,int(h*scale)//2*2
            for fr in ImageSequence.Iterator(im): dur+=fr.info.get('duration',40) or 40
            fps=max(4,min(50,1000*n_f/dur));o=f'{stem}{ext[1:]}.mp4'
            pr=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',f'{fps:.3f}','-i','-','-c:v','libx264','-crf','27','-preset','slow','-pix_fmt','yuv420p','-movflags','+faststart',os.path.join(OUT,o)],stdin=subprocess.PIPE)
            im.seek(0)
            for fr in ImageSequence.Iterator(im):
                f=fr.convert('RGBA');bg=Image.new('RGBA',f.size,(43,47,66,255));bg.alpha_composite(f)
                pr.stdin.write(bg.convert('RGB').resize((W,H),Image.LANCZOS).tobytes())
            pr.stdin.close();pr.wait()
            if pr.returncode or os.path.getsize(os.path.join(OUT,o))>size:
                shutil.copy(p,os.path.join(OUT,n)); return n,dict(f=n,k='img',w=w,h=h,a=1)
            return n,dict(f=o,k='anim',w=w,h=h)
        im=im.convert('RGBA' if ('A' in im.getbands() or 'transparency' in im.info) else 'RGB')
        rs=w>1800
        if rs: im=im.resize((1800,round(h*1800/w)),Image.LANCZOS)
        if ext=='.webp' and not rs and size<260_000: shutil.copy(p,os.path.join(OUT,n)); return n,dict(f=n,k='img',w=w,h=h)
        o=n if ext=='.webp' else f'{stem}{ext[1:]}.webp';q=os.path.join(OUT,o)
        im.save(q,'WEBP',quality=84,method=5)
        if ext=='.png':
            t=q+'.l'; im.save(t,'WEBP',lossless=True,method=4)
            if os.path.getsize(t)<os.path.getsize(q)*1.15: os.replace(t,q)
            else: os.remove(t)
        if os.path.getsize(q)>size and not rs:
            os.remove(q) if o!=n else None; shutil.copy(p,os.path.join(OUT,n)); o=n
        return n,dict(f=o,k='img',w=w,h=h)
    except Exception as e:
        shutil.copy(p,os.path.join(OUT,n)); print('keep',n,e); return n,dict(f=n,k='img')
if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True)
    with ProcessPoolExecutor(2) as ex: m=dict(ex.map(job,sorted(os.listdir(SRC)),chunksize=8))
    json.dump(m,open(sys.argv[3],'w'),separators=(',',':'))
    print(len(m),sum(os.path.getsize(os.path.join(OUT,f)) for f in os.listdir(OUT))//1_000_000,'MB')
