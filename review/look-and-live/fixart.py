import cv2,numpy as np
def tel(f,L,o=None):
    im=cv2.imread(o or f); m=np.zeros(im.shape[:2],'uint8')
    for x,y,rx,ry in L: cv2.ellipse(m,(x,y),(rx,ry),0,0,360,255,-1)
    cv2.imwrite(f,cv2.inpaint(im,m,5,cv2.INPAINT_TELEA))
tel('bg/05.png',[(1058,199,24,26),(1478,424,22,20)],'bg/05_o.png'); tel('bg/11.png',[(1215,247,22,22)]); tel('bg/04.png',[(1336,372,20,20),(1562,412,14,20)]); tel('bg/13.png',[(975,688,40,40)])
# whole pole for scene 5: wood below the gloves copied up behind them
a=cv2.imread('art/05.png'); po=cv2.imread('mk/05_pole.png',0); h=cv2.imread('mk/05_hands.png',0); h=cv2.dilate(h,np.ones((9,9),'uint8'))
c,l,st,_=cv2.connectedComponentsWithStats((po==0).astype('uint8'))
for i in range(1,c):
    if st[i,4]<2600: po[l==i]=255
A=a.copy(); M=po.copy(); y0,y1=394,556; M[y0:y1]=0
A[y0-3:y1,1140:1240]=a[y0-3+175:y1+175,1153:1253]; M[y0-3:y1,1140:1240]=po[y0-3+175:y1+175,1153:1253]; A[y0-3:y0,1140:1240]=a[y0-3:y0,1140:1240]; M[y0-3:y0]=po[y0-3:y0]
e=lambda y:np.nonzero(M[y,1140:1240])[0]
d0=e(558).min()-e(552).min(); d1=e(558).max()-e(552).max(); dd=(d0+d1)/2; print('jog',d0,d1)
for y in range(y0,y1):
    s_=dd*((y-y0)/(y1-y0)); Mx=np.float32([[1,0,s_],[0,1,0]]); A[y:y+1,1130:1250]=cv2.warpAffine(A[y:y+1,1130:1250],Mx,(120,1),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); M[y:y+1,1130:1250]=cv2.warpAffine(M[y:y+1,1130:1250],Mx,(120,1),flags=cv2.INTER_NEAREST)
cv2.imwrite('art/05p.png',A); cv2.imwrite('mk/05p_pole.png',M)
# scene 7/8: the wall and night sky behind Nicodemus
for n in ('07','08'):
    b=cv2.imread(f'bg/{n}_o.png').astype('float32'); src=cv2.imread(f'art/{n}.png').astype('float32')
    x0,x1=588,968; g=b.copy(); g[:,x0:x1]=b[:,x0-(x1-x0):x0][:,::-1]     # the street carries on: the left side mirrored
    w=np.zeros((1125,2000,1),'float32'); w[:752,x0:832]=1; w=cv2.GaussianBlur(w,(0,0),14)[...,None]; w[:,:x0]=0; w[:735,x0:x0+60]=1; b=b*(1-w)+g*w
    dk=np.exp(-((np.arange(2000)-895)/62.)**4)[None,:,None]*(1/(1+np.exp((np.arange(1125)-735)/14.)))[:,None,None]; b=b*(1-.62*dk)   # a dark alley
    cv2.imwrite(f'bg/{n}.png',np.clip(b,0,255).astype('uint8'))
cv2.imwrite('st/fx.png',np.hstack([a[300:640,1080:1300].repeat(2,0).repeat(2,1)[:680],cv2.copyMakeBorder(A[300:640,1080:1300].repeat(2,0).repeat(2,1),0,0,0,0,0)[:680]])); cv2.imwrite('st/fx2.png',np.hstack([cv2.imread('bg/07.png')[0:900,300:1200],cv2.bitwise_and(A,A,mask=M)[0:900,900:1500],cv2.resize(cv2.imread('bg/05.png'),(1600,900))]))
