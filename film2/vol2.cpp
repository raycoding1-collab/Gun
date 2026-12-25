// Volumetric renderer: storm deck, height fog with shadowed sun shafts, smoke / fire / spray puffs, many point lights.
#include <cmath>
#include <vector>
#include <algorithm>
#include <cstring>
#include <omp.h>
struct V{float x,y,z;}; static inline V operator+(V a,V b){return{a.x+b.x,a.y+b.y,a.z+b.z};} static inline V operator-(V a,V b){return{a.x-b.x,a.y-b.y,a.z-b.z};}
static inline V operator*(V a,float s){return{a.x*s,a.y*s,a.z*s};} static inline V operator*(V a,V b){return{a.x*b.x,a.y*b.y,a.z*b.z};} static inline float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
static inline float cl(float x,float a=0,float b=1){return x<a?a:(x>b?b:x);} static inline float sst(float a,float b,float x){x=cl((x-a)/(b-a));return x*x*(3-2*x);}
static inline V mixv(V a,V b,float t){return a*(1-t)+b*t;}
static const int N=128; static std::vector<float> NA,NB; // perlin-worley, worley detail
static inline float hsh(int x,int y,int z,int s){unsigned h=x*374761393u+y*668265263u+z*2147483647u*3u+s*1274126177u;h=(h^(h>>13))*1274126177u;h^=h>>16;return (h&0xffffff)/16777216.f;}
static float vnoise(float x,float y,float z,int per,int s){int X=floorf(x),Y=floorf(y),Z=floorf(z);float fx=x-X,fy=y-Y,fz=z-Z;fx=fx*fx*fx*(fx*(fx*6-15)+10);fy=fy*fy*fy*(fy*(fy*6-15)+10);fz=fz*fz*fz*(fz*(fz*6-15)+10);
 auto g=[&](int a,int b,int c){float gx,gy,gz;int A=((X+a)%per+per)%per,B=((Y+b)%per+per)%per,C=((Z+c)%per+per)%per;gx=hsh(A,B,C,s)*2-1;gy=hsh(A,B,C,s+7)*2-1;gz=hsh(A,B,C,s+13)*2-1;return gx*(x-X-a)+gy*(y-Y-b)+gz*(z-Z-c);};
 auto L=[](float a,float b,float t){return a+(b-a)*t;};return L(L(L(g(0,0,0),g(1,0,0),fx),L(g(0,1,0),g(1,1,0),fx),fy),L(L(g(0,0,1),g(1,0,1),fx),L(g(0,1,1),g(1,1,1),fx),fy),fz);}
static float worley(float x,float y,float z,int per,int s){int X=floorf(x),Y=floorf(y),Z=floorf(z);float m=9;for(int a=-1;a<2;a++)for(int b=-1;b<2;b++)for(int c=-1;c<2;c++){int A=((X+a)%per+per)%per,B=((Y+b)%per+per)%per,C=((Z+c)%per+per)%per;float dx=X+a+hsh(A,B,C,s)-x,dy=Y+b+hsh(A,B,C,s+3)-y,dz=Z+c+hsh(A,B,C,s+5)-z;m=std::min(m,dx*dx+dy*dy+dz*dz);}return 1-std::min(1.f,sqrtf(m));}
extern "C" void init_noise(){ if(NA.size())return; NA.resize(N*N*N);NB.resize(N*N*N);
#pragma omp parallel for schedule(dynamic)
 for(int k=0;k<N;k++)for(int j=0;j<N;j++)for(int i=0;i<N;i++){float x=i/(float)N,y=j/(float)N,z=k/(float)N;float p=0,a=1,n=0;for(int o=0,f=4;o<5;o++,f*=2){p+=a*vnoise(x*f,y*f,z*f,f,o*31);n+=a;a*=.55f;}p=cl(p/n*1.6f+.5f);
  float w=worley(x*5,y*5,z*5,5,1)*.6f+worley(x*11,y*11,z*11,11,2)*.28f+worley(x*22,y*22,z*22,22,3)*.12f; NA[(k*N+j)*N+i]=cl((p-(1-w)*.55f)/(1-(1-w)*.55f)*.9f+w*.18f);
  NB[(k*N+j)*N+i]=worley(x*8,y*8,z*8,8,4)*.55f+worley(x*17,y*17,z*17,17,5)*.3f+worley(x*34,y*34,z*34,34,6)*.15f;}}
static inline float tex(const std::vector<float>&T,float x,float y,float z){x*=N;y*=N;z*=N;float X=floorf(x),Y=floorf(y),Z=floorf(z);float fx=x-X,fy=y-Y,fz=z-Z;int i=((int)X)&127,j=((int)Y)&127,k=((int)Z)&127,i2=(i+1)&127,j2=(j+1)&127,k2=(k+1)&127;const float*t=T.data();
 #define A(a,b,c) t[((c)*N+(b))*N+(a)]
 float a=A(i,j,k)+(A(i2,j,k)-A(i,j,k))*fx,b=A(i,j2,k)+(A(i2,j2,k)-A(i,j2,k))*fx,c=A(i,j,k2)+(A(i2,j,k2)-A(i,j,k2))*fx,d=A(i,j2,k2)+(A(i2,j2,k2)-A(i,j2,k2))*fx;a+=(b-a)*fy;c+=(d-c)*fy;return a+(c-a)*fz;}
struct P{ float cam[3],r[3],u[3],f[3],tanx,tany; float sun[3],sunc[3]; float time,hole,swirl,fog,cover,flash; float sr[3],su[3],smin[2],smax[2]; float amb; int w,h,sw,sh,nl,np,frame,env; float zen[3],hor[3],am[3]; float glow,disc,dsmin,veil,rveil,cx,cy,basez; };
static const float ZB=640,ZT=1500;
static inline float hg(float c,float g){float d=1+g*g-2*g*c;return (1-g*g)/(12.566f*d*sqrtf(d));}
static float cloud(const P&q,V p,bool hi){ float ox=p.x-q.cx,oy=p.y-q.cy; float r=sqrtf(ox*ox+oy*oy); float vk=q.veil*sst(q.rveil+700,q.rveil-500,r); float zb=ZB-q.basez*vk*expf(-(r*r)/(700.f*700.f)); if(p.z<zb||p.z>ZT)return 0; float h=(p.z-zb)/(ZT-zb);
 float a=q.swirl*expf(-r/1100)+q.time*.035f*expf(-r/700); float c=cosf(a),s=sinf(a); float x=ox*c-oy*s,y=ox*s+oy*c; float b=tex(NA,x/6100+.13f+q.time*.0009f,y/6100+.41f,p.z/3300+.2f)*.62f+tex(NA,x/1730+.7f,y/1730+.2f,p.z/1500+.6f)*.38f;
 float cov=q.cover+vk-.9f*q.veil*sst(5200,9500,r); float g=sst(0,.12f,h)*sst(1,.45f,h); float d=(b*g-(1-cov))/std::max(cov,.05f); if(d<=0)return 0; if(hi){float e=tex(NB,x/760,y/760,p.z/620-q.time*.004f)*.6f+tex(NB,x/230+.3f,y/230,p.z/210)*.4f;d-=(1-e)*(.72f-.30f*vk)*(1-cl(d*1.05f));if(d<=0)return 0;} return std::min(d*1.6f,1.f)*(.0062f+.0063f*std::min(1.f,vk*1.6f)); }
static V sky(const P&q,V d){V s{q.sun[0],q.sun[1],q.sun[2]};float c=dot(d,s),z=std::max(d.z,0.f);V zen{q.zen[0],q.zen[1],q.zen[2]},hor{q.hor[0],q.hor[1],q.hor[2]};V k=mixv(hor,zen,powf(cl(z*1.7f),.45f));V sc{q.sunc[0],q.sunc[1],q.sunc[2]};float g=(powf(cl(c),7)*.05f+powf(cl(c),60)*.10f+powf(cl(c),900)*.35f)*q.glow;k=k*q.amb+sc*g;
 float n=tex(NA,d.x/(z+.12f)*.22f,d.y/(z+.12f)*.22f,.3f);k=k*(1+(n-.5f)*.10f); {float u=d.x/(z+.10f),v=d.y/(z+.10f);float a=.8f*u+.6f*v,b=-.6f*u+.8f*v;float w=tex(NA,a*.05f+.2f,b*.05f,.7f);float ci=tex(NA,a*.055f+w*.10f,b*.26f+w*.30f,.15f)*.55f+tex(NA,a*.16f+w*.2f,b*.85f+w*.5f,.55f)*.30f+tex(NB,a*.7f,b*2.6f,.4f)*.15f;ci=sst(.50f,.80f,ci+.16f*(w-.5f))*(1-q.veil*1.6f)*sst(.012f,.10f,z);if(ci>0)k=k*(1-.30f*ci)+(sc*(.075f+.16f*powf(cl(c),5))+V{q.hor[0],q.hor[1],q.hor[2]}*.55f)*ci;} if(!q.env&&q.disc>0&&c>.9998f)k=k+sc*(q.disc*sst(.999984f,.999991f,c)); return k;}
static inline V fire(float h){h=cl(h,0,3);float r=2.15f*h*h/(h+.34f);return V{r,r*(.125f+.36f*(1-expf(-h*.52f))),r*(.006f+.17f*(1-expf(-h*h*.20f)))};}   // cooling fire dims fast and stays orange; it never goes crimson
struct Puff{float x,y,z,rad,dens,ar,ag,ab,temp,seed;}; struct Li{float x,y,z,r,g,b,s;};
extern "C" void render_vol(const P*qp,const float*rgba,const float*depth,const float*shad,const Li*L,const Puff*PU,float*out,float*tout){ init_noise(); const P&q=*qp; const int w=q.w,h=q.h; V C{q.cam[0],q.cam[1],q.cam[2]},R{q.r[0],q.r[1],q.r[2]},U{q.u[0],q.u[1],q.u[2]},F{q.f[0],q.f[1],q.f[2]},S{q.sun[0],q.sun[1],q.sun[2]},SC{q.sunc[0],q.sunc[1],q.sunc[2]},SR{q.sr[0],q.sr[1],q.sr[2]},SU{q.su[0],q.su[1],q.su[2]};
 const int TS=16; int tw=(w+TS-1)/TS,th=(h+TS-1)/TS; std::vector<std::vector<int>> tile(tw*th);
 if(!q.env)for(int i=0;i<q.np;i++){V c=V{PU[i].x,PU[i].y,PU[i].z}-C;float z=dot(c,F),ra=PU[i].rad*1.05f;int x0=0,x1=tw-1,y0=0,y1=th-1;if(z<-ra)continue;if(z>ra*1.5f){float zz=z-ra*.6f;float px=dot(c,R)/z/q.tanx,py=dot(c,U)/z/q.tany,rx=ra/zz/q.tanx*1.15f,ry=ra/zz/q.tany*1.15f;x0=floorf((px-rx+1)*.5f*w/TS);x1=floorf((px+rx+1)*.5f*w/TS);y0=floorf((1-py-ry)*.5f*h/TS);y1=floorf((1-py+ry)*.5f*h/TS);if(x1<0||y1<0||x0>=tw||y0>=th)continue;x0=std::max(x0,0);y0=std::max(y0,0);x1=std::min(x1,tw-1);y1=std::min(y1,th-1);}for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++)tile[y*tw+x].push_back(i);}
 auto shadow=[&](V p){ if(!shad)return 1.f; float a=(dot(p,SR)-q.smin[0])/(q.smax[0]-q.smin[0])*q.sw-.5f,b=(dot(p,SU)-q.smin[1])/(q.smax[1]-q.smin[1])*q.sh-.5f;int i=floorf(a),j=floorf(b);if(i<0||j<0||i>=q.sw-1||j>=q.sh-1)return 1.f;float d=dot(p,S)+3;float fx=a-i,fy=b-j;auto g=[&](int x,int y){return shad[y*q.sw+x]>d?0.f:1.f;};return (g(i,j)*(1-fx)+g(i+1,j)*fx)*(1-fy)+(g(i,j+1)*(1-fx)+g(i+1,j+1)*fx)*fy;};
 const V amb0=V{q.am[0],q.am[1],q.am[2]}*q.amb;
#pragma omp parallel for schedule(dynamic,4)
 for(int y=0;y<h;y++){std::vector<float> ia,ib;std::vector<int> id; for(int x=0;x<w;x++){ V d; int I=y*w+x; if(q.env){float ph=(.5f-(x+.5f)/w)*6.2831853f,el=(.5f-(y+.5f)/h)*3.14159265f;d={cosf(el)*cosf(ph),cosf(el)*sinf(ph),sinf(el)};}else{float px=((x+.5f)/w*2-1)*q.tanx,py=(1-(y+.5f)/h*2)*q.tany;d=F+R*px+U*py;} float ln=sqrtf(dot(d,d));d=d*(1/ln);
  float al=rgba?cl(rgba[I*4+3]):0; float dep=(depth&&al>0)?depth[I]*(q.env?1:ln):1e9f; if(dep>5e4f)dep=5e4f; float tmax=al>.995f?dep:22000.f; if(d.z<-.001f)tmax=std::min(tmax,C.z/(-d.z)+5); 
  float j=fmodf(52.9829189f*fmodf(.06711056f*(x+5.588238f*(q.frame%64))+.00583715f*(y+5.588238f*(q.frame%64)),1.f),1.f);
  ia.clear();ib.clear();id.clear(); if(!q.env)for(int i:tile[(y/TS)*tw+x/TS]){V o=C-V{PU[i].x,PU[i].y,PU[i].z};float b=dot(o,d),c=dot(o,o)-PU[i].rad*PU[i].rad,D=b*b-c;if(D<=0)continue;D=sqrtf(D);float a0=std::max(-b-D,0.f),a1=std::min(-b+D,tmax);if(a1<=a0)continue;ia.push_back(a0);ib.push_back(a1);id.push_back(i);}
  V acc{0,0,0},Ld{0,0,0};float T=1,Td=1;bool got=false; float cs=dot(d,S);float ph=hg(cs,.72f)*.50f+hg(cs,.15f)*.50f,phc=hg(cs,.62f)*.55f+hg(cs,-.12f)*.45f; float t=.02f+j*.30f; bool first=true; int guard=0;
  while(t<tmax&&T>.004f&&guard++<2200){ V p=C+d*t; bool inc=p.z>ZB-230&&p.z<ZT; float ds=inc?std::max(20.f,.020f*t):std::max(9.f,.038f*t); if(p.z>=ZT)ds=std::max(ds,300.f); 
   if(!inc&&d.z>.01f&&p.z<ZB-230){float e=(ZB-230-p.z)/d.z;if(e>2&&e<ds)ds=e+.5f;}
   bool any=false;float mr=1e9f;for(size_t k=0;k<ia.size();k++){if(t>=ia[k]&&t<ib[k]){any=true;const Puff&u=PU[id[k]];mr=std::min(mr,std::min(u.rad*.15f,u.temp>0?std::max(.22f/u.dens,u.rad*.045f):std::max(.55f/u.dens,u.rad*.08f)));}else if(ia[k]>t&&ia[k]-t<ds)ds=std::max(ia[k]-t,.4f)+.02f;} if(any)ds=std::min(ds,std::max(mr,q.dsmin*.5f)); 
   if(first){ds*=.25f+.9f*j;first=false;} if(!got&&t+ds>dep){ds=std::max(dep-t,.004f);} V pm=C+d*(t+ds*(.25f+.5f*j));
   float hz=std::max(pm.z,0.f); float fg=q.fog*(1.9e-4f*expf(-hz/170)*(.45f+1.25f*tex(NB,pm.x/900+q.time*.004f,pm.y/900,pm.z/420))+3.2e-5f*expf(-hz/900)); float cd=(pm.z>ZB-230&&pm.z<ZT)?cloud(q,pm,true):0; 
   V src{0,0,0}; float sig=fg+cd; V pl{0,0,0},pd{0,0,0}; for(int i=0;i<q.nl;i++){V o=V{L[i].x,L[i].y,L[i].z}-pm;float r2=dot(o,o);float a=1/(r2+L[i].s*L[i].s)*expf(-sqrtf(r2)*(cd>0?.0016f:.0005f));pl=pl+V{L[i].r,L[i].g,L[i].b}*a;pd=pd+o*(a*L[i].r/sqrtf(r2+1));} float pdl=sqrtf(dot(pd,pd)),pdr=pdl/(pl.x+1e-9f); if(pdl>0)pd=pd*(1/pdl);
   float sh=1; if(fg>0){sh=shadow(pm);src=src+(SC*(ph*sh*2.1f)+amb0*.22f+pl*.08f)*fg;}
   if(cd>0){float od=0,sl=24;V sp=pm;V sd=V{S.x,S.y,S.z+.10f};for(int k=0;k<5;k++){sp=sp+sd*sl;od+=cloud(q,sp,k<2)*sl;sl*=1.75f;}float hh=cl((pm.z-ZB+150)/(ZT-ZB));float Ts=expf(-od*.85f)*.75f+expf(-od*.18f)*.25f;V am=mixv(amb0*.42f,amb0*1.35f,hh*hh);src=src+(SC*(phc*Ts*(1-.6f*expf(-cd*160))*1.5f)+am*.55f+pl*.08f)*cd;}
   if(any)for(size_t k=0;k<ia.size();k++)if(t>=ia[k]&&t<ib[k]){const Puff&u=PU[id[k]];V o=(pm-V{u.x,u.y,u.z})*(1/u.rad);float r=sqrtf(dot(o,o));if(r>1)continue;float sc=.22f/u.rad*.9f;float n=tex(NB,pm.x*sc*.9f+u.seed,pm.y*sc*.9f+u.seed*1.7f,pm.z*sc*.9f-q.time*.03f)*.65f+tex(NA,pm.x*sc*2.3f+u.seed,pm.y*sc*2.3f,pm.z*sc*2.3f)*.35f;n=n*.82f+.18f*tex(NB,pm.x*sc*6.1f+u.seed*3,pm.y*sc*6.1f,pm.z*sc*6.1f+u.seed);float e=sst(0,.42f,(1-r)*1.15f+(n-.56f)*1.9f)*cl((1-r)*6);if(e<=.001f)continue;float dn=u.dens*e;float b=dot(o,S),c=r*r-1;float ex=-b+sqrtf(std::max(b*b-c,0.f));float Ts=expf(-u.dens*u.rad*ex*.55f)*sh;V al_{u.ar,u.ag,u.ab};float ao=.35f+.65f*cl(r*r+.25f*o.z);src=src+al_*(SC*(phc*Ts*1.9f)+amb0*(.75f*ao)+pl*(.085f*(1-pdr+pdr*(.22f+1.35f*powf(cl(.5f+.5f*dot(o,pd)+.55f*(n-.5f)),1.8f)))))*dn;if(u.temp>0){float he=u.temp*cl(e*1.15f-.1f)*(.10f+1.85f*sst(.42f,.72f,n))*(1.20f-.80f*r);src=src+fire(he)*(dn*1.65f);}sig+=dn;}
   float tr=expf(-sig*ds);if(sig>1e-9f)acc=acc+src*(T*(1-tr)/sig);T*=tr;t+=ds; if(!got&&t>=dep-.006f){got=true;Ld=acc;Td=T;} }
  if(!got){Ld=acc;Td=T;} V bg=sky(q,d.z>0?d:V{d.x,d.y,.001f}); V c=acc*(1-al)+Ld*al+bg*(T*(1-al)); if(rgba)c=c+V{rgba[I*4],rgba[I*4+1],rgba[I*4+2]}*Td; out[I*3]=c.x;out[I*3+1]=c.y;out[I*3+2]=c.z; if(tout)tout[I]=al>.5f?Td:T; }}}
// orthographic depth map from the sun
extern "C" void raster_shadow(const float*v,const int*tri,const int*mstart,const int*mcount,const int*imesh,const float*imat,int ni,const P*qp,float*sm){ const P&q=*qp; std::fill(sm,sm+q.sw*q.sh,-1e9f); float kx=q.sw/(q.smax[0]-q.smin[0]),ky=q.sh/(q.smax[1]-q.smin[1]);
 std::vector<std::vector<float>> loc(omp_get_max_threads());
#pragma omp parallel
 {auto&B=loc[omp_get_thread_num()];B.assign(q.sw*q.sh,-1e9f);
#pragma omp for schedule(dynamic,8)
 for(int i=0;i<ni;i++){const float*M=imat+i*12;int m=imesh[i];auto X=[&](int id,float*o){const float*a=v+id*3;float p[3];for(int r=0;r<3;r++)p[r]=M[r*4]*a[0]+M[r*4+1]*a[1]+M[r*4+2]*a[2]+M[r*4+3];o[0]=(p[0]*q.sr[0]+p[1]*q.sr[1]+p[2]*q.sr[2]-q.smin[0])*kx;o[1]=(p[0]*q.su[0]+p[1]*q.su[1]+p[2]*q.su[2]-q.smin[1])*ky;o[2]=p[0]*q.sun[0]+p[1]*q.sun[1]+p[2]*q.sun[2];};
  for(int t=mstart[m];t<mstart[m]+mcount[m];t++){float a[3],b[3],c[3];X(tri[t*3],a);X(tri[t*3+1],b);X(tri[t*3+2],c);int x0=std::max(0,(int)floorf(std::min({a[0],b[0],c[0]}))),x1=std::min(q.sw-1,(int)ceilf(std::max({a[0],b[0],c[0]}))),y0=std::max(0,(int)floorf(std::min({a[1],b[1],c[1]}))),y1=std::min(q.sh-1,(int)ceilf(std::max({a[1],b[1],c[1]})));float D=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1]);if(fabsf(D)<1e-9f)continue;for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){float px=x+.5f,py=y+.5f;float u=((px-a[0])*(c[1]-a[1])-(c[0]-a[0])*(py-a[1]))/D,w=((b[0]-a[0])*(py-a[1])-(px-a[0])*(b[1]-a[1]))/D;if(u<-.02f||w<-.02f||u+w>1.02f)continue;float z=a[2]+u*(b[2]-a[2])+w*(c[2]-a[2]);float&s=B[y*q.sw+x];if(z>s)s=z;}}}
 }
 for(auto&B:loc)if(B.size())for(int i=0;i<q.sw*q.sh;i++)sm[i]=std::max(sm[i],B[i]); }
// additive glowing capsules (tracers, sparks, droplets): n x (x0,y0,x1,y1 px, radius px, depth, r,g,b)
extern "C" void splat(const float*s,int n,const float*depth,const float*alpha,float*img,int w,int h){for(int i=0;i<n;i++,s+=9){float R=std::max(s[4],.55f),k=std::min(1.f,s[4]/.55f);float R3=R*3.2f;int x0=std::max(0,(int)(std::min(s[0],s[2])-R3)),x1=std::min(w-1,(int)(std::max(s[0],s[2])+R3)),y0=std::max(0,(int)(std::min(s[1],s[3])-R3)),y1=std::min(h-1,(int)(std::max(s[1],s[3])+R3));float dx=s[2]-s[0],dy=s[3]-s[1],l2=dx*dx+dy*dy+1e-6f;for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){int I=y*w+x;if(alpha[I]>.5f&&depth[I]<s[5])continue;float px=x+.5f-s[0],py=y+.5f-s[1];float t=cl((px*dx+py*dy)/l2);float ex=px-t*dx,ey=py-t*dy;float g=expf(-(ex*ex+ey*ey)/(R*R))*k*(.04f+.96f*t*t);img[I*3]+=s[6]*g;img[I*3+1]+=s[7]*g;img[I*3+2]+=s[8]*g;}}}
// air layer clean-up: 5x5 average that never crosses a depth edge
extern "C" void airfilter(const float*a,const float*tr,const float*z,int w,int h,float*o,float*to){
#pragma omp parallel for schedule(static)
 for(int y=0;y<h;y++)for(int x=0;x<w;x++){int I=y*w+x;float z0=std::min(z[I],3e4f);float s[4]={0,0,0,0},W=0;for(int j=-2;j<=2;j++)for(int i=-2;i<=2;i++){int X=x+i,Y=y+j;if(X<0||Y<0||X>=w||Y>=h)continue;int K=Y*w+X;float d=fabsf(std::min(z[K],3e4f)-z0)/(z0*.05f+.02f);if(d>1.5f)continue;float g=expf(-(i*i+j*j)*.24f-d*1.5f);for(int c=0;c<3;c++)s[c]+=a[K*3+c]*g;s[3]+=tr[K]*g;W+=g;}for(int c=0;c<3;c++)o[I*3+c]=s[c]/W;to[I]=s[3]/W;}}
// motion blur that respects who is in front (tile-max reconstruction). v = screen travel in pixels while the shutter is open
extern "C" void mblur(const float*im,const float*v,const float*z,int w,int h,int n,float mx,float*o){
 int K=std::max(2,(int)ceilf(mx*.5f)+1),tw=(w+K-1)/K,th=(h+K-1)/K;std::vector<float> tm(tw*th*2,0.f),nm(tw*th*2,0.f);
 for(int y=0;y<h;y++)for(int x=0;x<w;x++){int I=y*w+x,t=(y/K)*tw+x/K;float a=v[I*2]*v[I*2]+v[I*2+1]*v[I*2+1],b=tm[t*2]*tm[t*2]+tm[t*2+1]*tm[t*2+1];if(a>b){tm[t*2]=v[I*2];tm[t*2+1]=v[I*2+1];}}
 for(int y=0;y<th;y++)for(int x=0;x<tw;x++){float b=0;for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++){int X=x+i,Y=y+j;if(X<0||Y<0||X>=tw||Y>=th)continue;float*q=&tm[(Y*tw+X)*2];float a=q[0]*q[0]+q[1]*q[1];if(a>b){b=a;nm[(y*tw+x)*2]=q[0];nm[(y*tw+x)*2+1]=q[1];}}}
#pragma omp parallel for schedule(dynamic,8)
 for(int y=0;y<h;y++)for(int x=0;x<w;x++){int I=y*w+x;float*q=&nm[((y/K)*tw+x/K)*2];float ln=sqrtf(q[0]*q[0]+q[1]*q[1]);if(ln<.6f){for(int c=0;c<3;c++)o[I*3+c]=im[I*3+c];continue;}
  float vx=std::max(sqrtf(v[I*2]*v[I*2]+v[I*2+1]*v[I*2+1])*.5f,.5f),zx=std::min(z[I],3e4f);float W=1.f/vx,s[3];for(int c=0;c<3;c++)s[c]=im[I*3+c]*W;float jt=fmodf(52.9829189f*fmodf(.06711056f*x+.00583715f*y,1.f),1.f)-.5f;
  for(int k=0;k<n;k++){float t=((k+.5f+jt)/n-.5f);float dx=q[0]*t,dy=q[1]*t;int X=(int)floorf(x+dx+.5f),Y=(int)floorf(y+dy+.5f);if(X<0||Y<0||X>=w||Y>=h)continue;if(X==x&&Y==y)continue;int J=Y*w+X;float d=sqrtf(dx*dx+dy*dy),zs=std::min(z[J],3e4f),vs=std::max(sqrtf(v[J*2]*v[J*2]+v[J*2+1]*v[J*2+1])*.5f,.5f);float e=.03f*std::min(zx,zs)+.02f;float f=cl(1-(zs-zx)/e),b=cl(1-(zx-zs)/e);float g=f*cl(1-d/vs)+b*cl(1-d/vx)+2*(1-sst(.95f*vs,1.05f*vs,d))*(1-sst(.95f*vx,1.05f*vx,d));W+=g;for(int c=0;c<3;c++)s[c]+=im[J*3+c]*g;}
  for(int c=0;c<3;c++)o[I*3+c]=s[c]/W;}}
