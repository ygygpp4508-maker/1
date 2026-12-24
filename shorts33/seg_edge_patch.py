import cv2,glob,numpy as np,os,sys,shutil
C='/home/user/eng/bounce/clips/snow_trip/segs'
def patch(im,X0,y0,y1,sl):
    h,w=im.shape[:2]; xs=np.arange(X0-8,w); ys=np.arange(y0,y1)
    gx,gy=np.meshgrid(xs,ys)
    mx=np.where(gx>=X0,2*X0-gx,gx).astype(np.float32); my=(gy-sl*(gx-mx)).astype(np.float32)
    src=cv2.remap(im,mx,my,cv2.INTER_LINEAR).astype(np.float32)
    a=np.minimum(1,np.minimum(gy-y0,y1-1-gy)/14.0)*np.clip((gx-(X0-8))/8.0,0,1); a=a[...,None]
    o=im.copy(); o[y0:y1,X0-8:w]=(src*a+im[y0:y1,X0-8:w]*(1-a)+.5).astype(np.uint8); return o
if __name__=='__main__':
    X=dict([(46,(650,672,785,.075)),(61,(655,672,785,.075)),(62,(664,680,770,.02))])
    rows=[]
    for i,(X0,y0,y1,sl) in X.items():
        bk=f'/tmp/orig{i}'
        if not os.path.exists(bk): shutil.copytree(f'{C}/{i}/frames',bk)
        f=sorted(glob.glob(bk+'/*.png')); r=[]
        for j,p in enumerate(f):
            im=cv2.imread(p); o=patch(im,X0,y0,y1,sl); cv2.imwrite(f'{C}/{i}/frames/'+os.path.basename(p),o,[cv2.IMWRITE_PNG_COMPRESSION,1])
            if j in [0,len(f)//5,2*len(f)//5,3*len(f)//5,len(f)-1]: r+= [im[640:840,540:],o[640:840,540:]]
        rows.append(np.hstack(r))
    cv2.imwrite('/tmp/p.png',np.vstack(rows))
