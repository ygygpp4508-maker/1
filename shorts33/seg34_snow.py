import cv2,numpy as np,os
C='/home/user/eng/bounce/clips/snow_trip'; S=C+'/segs/34/frames/'; B='/tmp/orig34/'
import shutil
if not os.path.exists(B): shutil.copytree(S,B)
L=lambda k: cv2.imread(B+'%04d.png'%k)
f22=L(22); 
# 눈덩이 그림 떼기
cx,cy,r=177,780,50
box=f22[cy-r-8:cy+r+8,cx-r-8:cx+r+8]; h=box.shape[0]
m=np.full(box.shape[:2],cv2.GC_BGD,np.uint8); cv2.circle(m,(h//2,h//2),r+3,cv2.GC_PR_FGD,-1); cv2.circle(m,(h//2,h//2),r-16,cv2.GC_FGD,-1)
cv2.grabCut(box,m,None,np.zeros((1,65)),np.zeros((1,65)),6,cv2.GC_INIT_WITH_MASK)
fg=((m==1)|(m==3)).astype(np.uint8); n,l,st,_=cv2.connectedComponentsWithStats(fg); fg=(l==1+np.argmax(st[1:,4])).astype(np.uint8)
c=max(cv2.findContours(fg,0,1)[0],key=cv2.contourArea); (ex,ey),er=cv2.minEnclosingCircle(c); print('ball',ex-h/2,ey-h/2,er)
al=np.zeros((h,h),np.uint8); cv2.fillPoly(al,[cv2.convexHull(c)],255); al=cv2.GaussianBlur(cv2.erode(al,np.ones((3,3))),(3,3),0)
bx,by=cx+ex-h/2,cy+ey-h/2
x0,x1,y0,y1=140,262,862,985        # 머리 자리
N=6; tx,ty=188,905
for j in range(N):
    k=23+j; im=L(max(k,24)).copy()
    # 카메라 이동량 맞추기
    a=cv2.cvtColor(f22[980:1240,60:700],6).astype(np.float32); b=cv2.cvtColor(im[980:1240,60:700],6).astype(np.float32)
    W=np.eye(2,3,dtype=np.float32); _,W=cv2.findTransformECC(b,a,W,cv2.MOTION_AFFINE,(3,60,1e-5),None,5)
    T=np.array([[1,0,60],[0,1,980],[0,0,1.]]); W3=T@np.vstack([W,[0,0,1]])@np.linalg.inv(T)
    w=cv2.warpAffine(f22,W3[:2].astype(np.float32),(720,1280),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP)
    msk=np.zeros((1280,720),np.float32); msk[893:y1,163:x1]=1; msk[y0:893,176:x1]=1; msk=cv2.GaussianBlur(msk,(7,7),0)[...,None]
    im=im*(1-msk)+w*msk
    u=(j+1)/N; u=u*u*(3-2*u); s=1-.48*u
    X=bx+(tx-bx)*u; Y=by+(ty-by)*u-38*4*u*(1-u)*.5
    M=np.array([[s,0,X-ex*s],[0,s,Y-ey*s]],np.float32)
    sp=cv2.warpAffine(box,M,(720,1280),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE); A=(cv2.warpAffine(al,M,(720,1280))/255.)[...,None]
    im=(im*(1-A)+sp*A+.5).clip(0,255).astype(np.uint8)
    cv2.imwrite(S+'%04d.png'%k,im); cv2.imwrite(C+'/frames/%04d.png'%(1773+k),im)
cv2.imwrite('/tmp/q.png',np.vstack([np.hstack([cv2.imread(S+'%04d.png'%k)[660:1010,60:420] for k in r_]) for r_ in (range(22,26),range(26,30))]))
