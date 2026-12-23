// Shared between OpenGL 3.3 and WebGL 2. Coordinates start at the top left.
// Lengths are in units of the shorter picture dimension.
uniform vec2 resolution;
uniform sampler2D plate;
uniform vec2 sourceSize;
uniform vec2 anchor;
uniform vec3 sound;      // low body, middle register, high attack
uniform vec3 tint;
uniform float clockTime;
uniform float gain;
uniform float scale;
uniform float strength;
uniform int form;        // 0 = plate, 1 = iris, 2 = thread, 3 = orbit
out vec4 frag;
const float PI=3.14159265;
const float TAU=6.28318531;
float sq(float x) { return x*x; }
float bell(float x) { return exp(-x*x); }
mat2 spin(float a) { return mat2(cos(a),sin(a),-sin(a),cos(a)); }
float noiseAt(vec2 p) {
    vec3 q=fract(p.xyx*vec3(.1031,.1030,.0973));
    q+=dot(q,q.yzx+33.33);
    return fract((q.x+q.y)*q.z);
}
vec3 dusk(vec2 p) {
    vec2 q=p-vec2(.08*cos(.47*clockTime),-.34+.04*sin(clockTime*.79));
    float r=length(q), d=r-.36;
    vec3 sky=mix(vec3(.026,.031,.076),vec3(.256,.117,.14),smoothstep(-.72,.46,p.y));
    sky+=vec3(.66,.131,.027)*exp(-4.2*abs(d));
    sky=mix(sky, mix(vec3(1.,.12,.054),vec3(1.,.69,.38),
            smoothstep(-.38,.36,q.y)),1.-smoothstep(-.002,.002,d));
    sky+=vec3(.15,.04,.002)*bell((p.y-.14)*7.);
    // A segmented reflection falls off into the deep foreground.
    if(p.y>.16) {
        float row=floor(p.y*1150.);
        float w=(noiseAt(vec2(row,floor(clockTime*8.)))-.5)*.11;
        vec3 water=vec3(.026,.036,.078)+vec3(.62,.205,.094)*exp(-6.*(p.y-.16))
              *(.54+noiseAt(vec2(row,1.))*.5)*bell((q.x+w)*3.);
        sky=mix(sky,water,smoothstep(.16,.165,p.y));
    }
    return sky*(1.-.53*smoothstep(.33,1.,length(p)))+.043*(noiseAt(gl_FragCoord.xy)-.5);
}
vec3 base(vec2 uv) {
    if(sourceSize.x==0.) return dusk((uv-.5)*resolution/min(resolution.x,resolution.y));
    vec2 ratio=resolution/sourceSize;
    return texture(plate,(uv-.5)*ratio/max(ratio.x,ratio.y)+.5).rgb;
}
// The front edge and its internal reflection share a moving light rig.
vec3 silk(float x, float theta, float twist, float high) {
    float spec=.5+.5*sin(3.0*theta+twist+x*3.3);
    float roll=sin(theta*2.-twist*.52+x*2.);
    vec3 cool=vec3(.18,.51,.86);
    vec3 col=mix(cool,tint,.5+.5*roll);
    col*=.19+.74*spec;
    col+=vec3(1.,.95,.86)*(.95+.55*high)*pow(spec,13.);
    col+=.8*tint*pow(.5+.5*cos(5.*theta+twist*2.-x*4.),18.);
    return col;
}
vec3 shell(vec2 p, vec3 bg, vec3 s, float aa) {
    float t=clockTime;
    float a=atan(p.y,p.x+1e-7);
    float r=length(p);
    float b=s.x, m=s.y, h=s.z;
    float phase=3.*a-t*1.55+.38*m;
    float center=.27+.038*b+.037*sin(phase)+.025*cos(2.*a+t*.87)+.014*sin(7.*a+t*.8);
    float turn=2.*a+t*1.25+.69*sin(phase)+.19*m;
    float width=.028+.122*sq(cos(turn))+.026*b;
    float u=(r-center)/width;
    float edge=abs(u);
    float light=sin(turn)*.5+.5;
    vec3 col=bg*mix(1.,.42,1.-smoothstep(.6,1.18,edge));
    col+=tint*(.13+.09*b)*bell((edge-1.)*3.);
    if(edge>1.18) return col;
    float x=clamp(u,-1.,1.);
    float fold=sin(a*14.+t*1.4+2.6*x+.2*h);
    float angle=a+.27*fold+.15*x;
    vec3 glass=silk(x,angle,turn+.3*fold,h);
    float lines=(x+.04*fold+.04*cos(12.*a-t*2.+x*3.))*11.;
    float pitch=aa*11./width;
    float crest=abs(fract(lines+.5)-.5);
    float threads=1.-smoothstep(.04,.09+min(.34,pitch*.58),crest);
    float fringe=1.-smoothstep(aa*.22,aa*1.25,abs(r-center)-width);
    float vein=pow(.5+.5*sin(72.*a+5.*x+sin(phase)*6.),6.);
    vec3 inside=glass*(.48+.34*fold+.31*light)+.11*bg;
    inside+=threads*(.2+.59*light)*(.36+glass);
    inside+=vein*.3*tint;
    inside+=vec3(1.,.88,.58)*(.45+light)*bell((edge-.97)*38.);
    return mix(col,inside,fringe);
}
// Each guide carries a film of metal and a comb of refracting cores.
vec3 strands(vec2 p, vec3 bg, vec3 s, float aa) {
    float t=clockTime;
    float b=s.x, m=s.y, h=s.z;
    float r=length(p);
    float a=atan(p.y,p.x+1e-7);
    bool wire=form==2;
    float len=.46+.083*b;
    float y=p.y/len;
    if(wire && abs(y)>1.) return bg;
    float taper=wire?sqrt(max(0.,1.-y*y)):1.;
    float axis=wire?p.x:r;
    float angle=wire?y*3.1:a;
    float sway=wire?.078*sin(y*3.+t*1.2)*taper:.272+.042*b+.022*cos(a*3.+t);
    vec3 col=bg;
    for(int i=0;i<5;i++){
        float f=float(i)*TAU/5.;
        float tilt=angle*2.+f+t*1.45+.42*sin(angle-t*.87)+.29*m;
        float ripple=sin(angle*3.-t*1.65+f);
        float amp=wire?.121+.058*b:.082+.032*m;
        float line=sway+taper*(amp*sin(tilt)+.021*ripple);
        float wid=taper*(.005+.037*sq(cos(tilt+1.1*ripple))+.009*b)+.0001;
        float gap=abs(axis-line)-wid;
        col+=.06*tint*bell(gap*28.);
        if(gap>aa*2.) continue;
        float u=clamp((axis-line)/wid,-1.,1.);
        float g=cos((u*5.+ripple*.3)*PI);
        float spec=.5+.5*cos(tilt+angle-t*1.28);
        float opacity=smoothstep(-aa,aa,-gap);
        vec3 foil=silk(u,angle+f,tilt,h);
        foil*=.58+.39*g;
        foil+=pow(spec,10.)*vec3(1.,.87,.7)*(.84+.6*h);
        foil+=.62*tint*bell((abs(u)-.9)*16.);
        col=mix(col,foil,opacity*(.79+.16*g));
    }
    return col;
}
void main(){
    vec2 uv=gl_FragCoord.xy/resolution;
#ifdef BROWSER
    uv.y=1.-uv.y;
#endif
    vec3 bg=base(uv);
    vec3 s=min(vec3(1.6),sound*gain);
    float span=scale*min(resolution.x,resolution.y);
    vec2 p=(uv-anchor)*resolution/span;
    vec3 rgb=bg;
    if(form==1) rgb=shell(spin(.21*clockTime)*p,bg,s,1./span);
    if(form>=2) rgb=strands(spin(form==2?.28*sin(clockTime*1.3):-.31*clockTime)*p,bg,s,1./span);
    frag=vec4(mix(bg,rgb,strength),1.);
}
