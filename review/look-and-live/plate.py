import cv2,numpy as np,onnxruntime as o,sys,glob
so=o.SessionOptions(); so.intra_op_num_threads=2
s=o.InferenceSession('../models/seg/lama.onnx',so)
for n in sys.argv[1:]:
    im=cv2.imread(f'art/{n}.png'); M=np.zeros(im.shape[:2],'uint8')
    for f in glob.glob(f'mk/{n}_*.png'):
        if 'basket' in f: continue
        M|=cv2.imread(f,0)
    M=cv2.dilate(M,cv2.getStructuringElement(2,(19,19)))
    a=cv2.resize(im,(1138,640),interpolation=cv2.INTER_AREA); m=(cv2.resize(M,(1138,640))>10).astype('uint8')
    W=np.zeros((640,1138,1),'float32'); O=np.zeros((640,1138,3),'float32')
    r=np.minimum(np.arange(512),511-np.arange(512))+1.; w=np.minimum.outer(r,r)[...,None]
    for y in (0,128):
        for x in (0,209,418,626):
            t=a[y:y+512,x:x+512]; k=m[y:y+512,x:x+512]
            q=s.run(None,{'image':(t[:,:,::-1].transpose(2,0,1)[None]/255.).astype('float32'),'mask':k[None,None].astype('float32')})[0][0].transpose(1,2,0)[:,:,::-1]
            if q.max()<2: q=q*255
            O[y:y+512,x:x+512]+=q*w; W[y:y+512,x:x+512]+=w
    f=cv2.resize(np.clip(O/W,0,255).astype('uint8'),(2000,1125),interpolation=cv2.INTER_CUBIC)
    A=cv2.GaussianBlur(M,(0,0),3)[...,None]/255.; A=np.maximum(A,(M>0)[...,None]*1.)
    cv2.imwrite(f'bg/{n}.png',(im*(1-A)+f*A).astype('uint8')); print(n)
