"use strict";
var G=globalThis,now=(G.performance&&G.performance.now)?function(){return G.performance.now();}:Date.now,log=G.print?G.print:function(s){G.console.log(s);};
var W=320,H=180,f=Float32Array;
var M=new f([.8,.1,-.5,0,-.2,.95,.1,0,.5,.05,.85,0]),L=new f([.5,.7,.5,-.6,.3,.7,0,-.8,.6]),C=new f([.8,.7,.6,.2,.3,.4,.1,.1,.2]);
var N=25000,P=new f(N*9),Nn=new f(N*9),O=new f(N*18+18),Z=new f(N),hd=new Int32Array(1024),nx=new Int32Array(N),S=new f(N*10),T=new Uint32Array(4096),F=new Uint32Array(W*H),ZB=new f(W*H);
var rs=12345;function rnd(){rs=(Math.imul(rs,1103515245)+12345)&0x7fffffff;return rs/2147483648;}
for(var i=0;i<N*9;i++){P[i]=rnd()*8-4;Nn[i]=rnd()*2-1;}for(i=0;i<4096;i++)T[i]=rnd()*16777215;
var sx=new f(3),sy=new f(3);
function geom(n){var m0=M[0],m1=M[1],m2=M[2],m4=M[4],m5=M[5],m6=M[6],m8=M[8],m9=M[9],m10=M[10],out=0,o=0;for(var t=0;t<n;t++){var zz=0;
 for(var k=0;k<3;k++){var i=(t*3+k)*3,x=P[i],y=P[i+1],z=P[i+2],ex=m0*x+m1*y+m2*z,ey=m4*x+m5*y+m6*z,ez=m8*x+m9*y+m10*z+12;
  var a=Nn[i],b=Nn[i+1],c=Nn[i+2],na=m0*a+m1*b+m2*c,nb=m4*a+m5*b+m6*c,nc=m8*a+m9*b+m10*c,r=.2,g=.2,bl=.25;
  for(var l=0;l<9;l+=3){var d=na*L[l]+nb*L[l+1]+nc*L[l+2];if(d>0){r+=d*C[l];g+=d*C[l+1];bl+=d*C[l+2];}}
  if(r>1)r=1;if(g>1)g=1;if(bl>1)bl=1;var iz=1/ez,X=160+ex*iz*200,Y=90-ey*iz*200;sx[k]=X;sy[k]=Y;zz+=ez;O[o]=X;O[o+1]=Y;O[o+2]=iz;O[o+3]=r;O[o+4]=g;O[o+5]=bl;o+=6;}
 var ar=(sx[1]-sx[0])*(sy[2]-sy[0])-(sx[2]-sx[0])*(sy[1]-sy[0]);if(ar<=0)o-=18;else{Z[out]=zz;out++;}}return out;}
function split(n){var m=0,t,b;for(b=0;b<1024;b++)hd[b]=-1;for(t=0;t<n;t++){b=(Z[t]*20|0)&1023;nx[t]=hd[b];hd[b]=t;}
 for(b=1023;b>=0;b--)for(t=hd[b];t>=0;t=nx[t]){var o=t*18,ax=O[o],ay=O[o+1],bx=O[o+6],by=O[o+7],cx=O[o+12],cy=O[o+13],ab=(bx-ax)*(bx-ax)+(by-ay)*(by-ay),bc=(cx-bx)*(cx-bx)+(cy-by)*(cy-by),ca=(ax-cx)*(ax-cx)+(ay-cy)*(ay-cy),q;
  if(bc>=ab&&bc>=ca){q=ax;ax=bx;bx=cx;cx=q;q=ay;ay=by;by=cy;cy=q;ab=bc;}else if(ca>=ab&&ca>=bc){q=ax;ax=cx;cx=bx;bx=q;q=ay;ay=cy;cy=by;by=q;ab=ca;}
  var u=((cx-ax)*(bx-ax)+(cy-ay)*(by-ay))/ab,fx=ax+u*(bx-ax),fy=ay+u*(by-ay),len=Math.sqrt(ab),h=Math.sqrt((cx-fx)*(cx-fx)+(cy-fy)*(cy-fy)),th=Math.atan2(by-ay,bx-ax);
  S[m]=fx;S[m+1]=fy;S[m+2]=th;S[m+3]=u*len;S[m+4]=h;S[m+5]=fx;S[m+6]=fy;S[m+7]=th;S[m+8]=(1-u)*len;S[m+9]=h;m+=10;}return m/10;}
function raster(reps){var px=0;for(var r=0;r<reps;r++){var x0=10,y0=10,x1=110,y1=20,x2=40,y2=100,iA=1/((x1-x0)*(y2-y0)-(x2-x0)*(y1-y0));
 for(var y=10;y<100;y++)for(var x=10;x<110;x++){var w1=((x-x0)*(y2-y0)-(x2-x0)*(y-y0))*iA,w2=((x1-x0)*(y-y0)-(x-x0)*(y1-y0))*iA,w0=1-w1-w2;if(w0<0||w1<0||w2<0)continue;
  var iz=w0*.1+w1*.12+w2*.09+r*1e-4,p=y*W+x;if(iz<=ZB[p])continue;ZB[p]=iz;var z=1/iz,u=(w1*8*z*8|0)&63,v=(w2*8*z*8|0)&63,c=T[v*64+u],li=w0*100+150|0;
  F[p]=0xff000000|((((c>>16)&255)*li>>8)<<16)|((((c>>8)&255)*li>>8)<<8)|((c&255)*li>>8);px++;}}return px;}
[3286,25000].forEach(function(n){var rep=n>9999?20:100,v=0,t=now();for(var i=0;i<rep;i++){M[2]=-.5+i*1e-4;v+=geom(n);}log("geom "+n+": "+((now()-t)/rep).toFixed(3)+" ms (vis "+(v/rep|0)+")");});
var v=geom(3286),t=now(),k=0;for(i=0;i<100;i++)k+=split(v);log("split "+v+" tris: "+((now()-t)/100).toFixed(3)+" ms ("+k/100+" sprites)");
t=now();var px=raster(300);log("raster "+px+" px "+((now()-t)*1e6/px).toFixed(1)+" ns/px (sum "+F[50*W+50]+")");
