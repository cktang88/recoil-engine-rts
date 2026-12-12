#version 150 compatibility
uniform sampler2D hull;
uniform sampler2D finish;
uniform sampler2D field;
uniform sampler2D integratedBRDF;
uniform vec4 finishParams; // local ground, paint offset.xy, projected diameter / height
uniform vec3 livery;
uniform vec3 cameraPos;
uniform vec4 hitPatch;
uniform vec4 hitMotion;
uniform float seconds;
uniform int lampCount;
uniform vec4 lightPos[4]; // world xyz and reciprocal range
uniform vec3 flux[4];
in vec3 eye;
in vec3 N;
in vec2 uv;
in vec3 localPos;
in float accessLight;

float sq(float x){return x*x;}
vec3 fresnel(vec3 f0, float c){return f0+(1.-f0)*pow(1.-clamp(c,0.,1.),5.);}
vec3 film(vec3 x){
    return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);
}

// Broad bands of dusk sky, warm sun and a cold highlight on rolled edges.
// Rough surfaces pick up wider, dimmer reflections.
vec3 environment(vec3 r,float a){
    float horizon=exp2(-abs(r.y+.025)*(9.-6.*a));
    vec3 sky=mix(vec3(.81,.93,1.06),vec3(.18,.245,.36),max(r.y,0.));
    vec3 ground=vec3(.17,.105,.08)*(1.1+r.y);
    vec3 skyLight=vec3(1.17,1.38,1.64)*pow(max(0.,dot(r,normalize(vec3(.62,.27,-.71)))),45.-35.*a);
    float sunset=pow(max(dot(r,normalize(vec3(-.9,.15,-.35))),0.),8.);
    return mix(ground,sky,smoothstep(-.065-.27*a,.07+.24*a,r.y))+
        vec3(1.,.52,.22)*sunset*3.*horizon+skyLight*(1.-a)+vec3(.3,.4,.6)*horizon;
}

// GGX distribution, height-correlated Smith visibility and a thin
// dielectric coat on the painted metal.
vec3 brdf(vec3 n,vec3 v,vec3 l,vec3 f0,vec3 diffuse,float rough,float coat) {
    vec3 h=normalize(v+l);
    float nl=max(dot(n,l),0.),nv=max(dot(n,v),.001);
    float nh=max(dot(n,h),0.),vh=max(dot(v,h),0.);
    float a2=sq(sq(rough));
    float D=a2/(3.14159*sq(nh*nh*(a2-1.)+1.));
    float G=.5/max(.001,nl*sqrt(nv*nv*(1.-a2)+a2)+nv*sqrt(nl*nl*(1.-a2)+a2));
    vec3 F=fresnel(f0,vh);
    vec3 under=(1.-F)*diffuse/3.14159+D*G*F;
    float filmF=coat*(.039+.961*pow(1.-vh,5.));
    // Broaden the clear coat on sanded enamel to avoid white pinpricks.
    float width=mix(.006,.034,rough);
    float filmD=width/(3.14159*sq(1.+(width-1.)*nh*nh));
    return nl*(under*(1.-filmF)+filmD*filmF*.38);
}

void main(){
    // Even the smallest facets sample their own material stripe. Coarser
    // mip levels would otherwise bleed lamps and team colors into rubber.
    vec2 dx=dFdx(uv),dy=dFdy(uv);
    dx*=.010/max(.010,max(abs(dx.x),abs(dx.y)/16.));
    dy*=.010/max(.010,max(abs(dy.x),abs(dy.y)/16.));
    vec4 paint=textureGrad(hull,uv,dx,dy);
    vec3 m=textureGrad(finish,uv,dx,dy).rgb;
    // Desaturate broad enamel panels at inspection distance. The field
    // recognition pass below can still use the full team pigment.
    vec3 enamelTint=mix(livery,vec3(.27,.285,.29),.29);
    vec3 base=mix(paint.rgb,enamelTint,min(1.,paint.a*1.13));
    float dist=length(eye);
    vec3 n=normalize(N),v=normalize(eye);
    // Small units share a cheap material path. The branch is uniform
    // across each draw, so texture gradients inside it remain valid.
    float closeup=smoothstep(.073,.29,finishParams.w);
    float access=mix(.64+.36*accessLight,.28+.72*accessLight,closeup);
    float dust=0.;
    float rough=m.b;
    if (finishParams.w>.073) {
        // Two non-parallel projections in piece space keep abrasion and
        // embedded dust attached to moving armor at every model scale.
        vec2 coord=localPos.xz+localPos.y*vec2(.41,-.86);
        vec2 detail=localPos.xy+localPos.z*vec2(-.72,.56);
        vec3 masks=texture(field,coord/54.+finishParams.yz).rgb;
        vec4 fine=texture(field,detail/17.+finishParams.zy);
        float enamel=(1.-smoothstep(.56,.82,m.g))*(1.-step(.1,m.r))*smoothstep(.17,.35,paint.g);
        float exposed=1.-smoothstep(.08,.32,m.r);
        float grit=fine.b-.5;
        // Broad runoff marks on vertical plates. Sample in local space so they
        // travel with the part even while the turret turns.
        float streak=texture(field,coord/vec2(9.,73.)+finishParams.yz).g-.5;
        float stain=(masks.g-.5)*.60+(fine.g-.5)*.26
                   +streak*(1.-abs(n.y))*.37;
        float patch=masks.r*enamel*closeup;
        // Dirt collects around the recessed joints, leaving the broad
        // exposed planes and polished edges readable at inspection distance.
        float deposits=sq(1.-accessLight)*exposed*closeup;
        base*=mix(vec3(1.),vec3(.68,.62,.54),deposits);
        rough+=.22*deposits;
        base*=mix(vec3(1.),vec3(.78,.81,.82),patch);
        base*=1.+(stain*.22+grit*.12)*exposed*closeup;
        // Scuffed enamel first exposes a dark undercoat. Deep cuts reach
        // metal and catch the same sun and local lights as unpainted steel.
        float scuff=closeup*enamel*accessLight*fine.a;
        float chip=smoothstep(.23,.71,scuff);
        base=mix(base,vec3(.16,.175,.18),min(.8,scuff*1.75));
        base=mix(base,vec3(.56,.54,.48),chip);
        m.g=mix(m.g,.91,chip);
        rough=mix(rough,.35,chip);
        float height=cameraPos.y-eye.y-finishParams.x;
        dust=1.-smoothstep(1.,10.,height+stain*11.+grit*4.);
        dust*=exposed*closeup*(.41+.28*stain);
        base=mix(base,vec3(.36,.302,.244),dust);
        rough+=(grit*.21+stain*.16)*closeup+dust*.32;
        // Screen-space surface gradient for piece-local height relief.
        vec3 dpdx=dFdx(-eye),dpdy=dFdy(-eye);
        vec3 rx=cross(dpdy,n),ry=cross(n,dpdx);
        float det=dot(dpdx,rx);
        float relief=.008*grit+.012*m.g+.014*stain-.026*scuff;
        vec3 slope=(dFdx(relief)*rx+dFdy(relief)*ry)*sign(det)/max(1.e-7,abs(det));
        n=normalize(n-closeup*slope/max(1.,length(slope)*16.));
    }
    // Broaden undersampled specular lobes before they turn into sparkles.
    vec3 dnx=dFdx(n),dny=dFdy(n);
    rough=clamp(sqrt(rough*rough+min(.09,.28*(dot(dnx,dnx)+dot(dny,dny)))),.22,.96);
    float metal=m.g*(1.-dust);
    float coat=.23*max(paint.a,1.-metal)*smoothstep(.17,.51,max(base.r,base.b))*(1.-dust);
    vec3 albedo=pow(max(base,vec3(.001)),vec3(2.2));
    float nv=clamp(dot(n,v),0.,1.);
    vec3 f0=mix(vec3(.04),albedo,metal);
    vec3 diff=albedo*(1.-metal);
    vec3 sun=normalize(vec3(-.78,.52,-.34));
    vec3 color=brdf(n,v,sun,f0,diff,rough,coat)*vec3(4.3,3.55,2.71);
    vec3 ambient=mix(vec3(.162,.127,.105),vec3(.57,.638,.75),n.y*.5+.5);
    color*=.54+.46*access;
    color+=ambient*diff*access;
    vec3 R=reflect(-v,n);
    // Split-sum specular. The public-domain BAR LUT stores the Fresnel scale
    // and bias. Clamp inside texels to avoid wrapping the grazing edge.
    // Recoil loads PNGs top row first. The glossy row is at the bottom.
    vec2 ab=textureLod(integratedBRDF,clamp(vec2(nv,1.-rough),.001,.999),0.).rg;
    color+=environment(R,rough)*(f0*ab.x+ab.y)*access;
    vec3 rim=normalize(vec3(.44,.28,.85));
    color+=brdf(n,v,rim,f0,diff,rough,coat)*vec3(1.25,1.63,2.04)*access;
    color+=pow(1.-nv,3.)*vec3(.082,.105,.146)*max(.25,n.y+.55)*access;
    // World-space point lights are selected for each rigid unit, so all its
    // joints respond consistently to power cores, volleys and hot debris.
    for (int i=0;i<lampCount;i++) {
        vec3 delta=lightPos[i].xyz-cameraPos+eye;
        float d2=dot(delta,delta);
        float q=d2*sq(lightPos[i].w);
        float falloff=sq(clamp(1.-q,0.,1.))/(.06+q);
        vec3 dir=delta*inversesqrt(max(.01,d2));
        color+=flux[i]*falloff*(brdf(n,v,dir,f0,diff,max(rough,.29),coat)+diff*.033);
    }
    color=pow(film(max(color,vec3(0.))*.81),vec3(.45455));
    // Recessed optical glass keeps its reflection. The brightest point
    // sources are warm work lamps and the small amber warning indicators.
    float marker=step(paint.g*2.,paint.r);
    float lamp=smoothstep(.70,.82,m.r);
    float pulse=smoothstep(.83,.97,sin(seconds*5.1+localPos.z*.09));
    vec3 energy=mix(vec3(.05,.50,.65),vec3(1.,.215,.025)*(.78+.22*pulse),marker);
    energy=mix(energy,vec3(1.,.96,.81),lamp);
    color+=energy*smoothstep(.08,.56,m.r)*.66;
    color=mix(color,vec3(.95,.91,.77),lamp*.6);
    // Preserve value separation as the armor shrinks to a few dozen pixels.
    // Team stripes stay vivid in shade, while rubber and gaps stay dark.
    float fieldView=1.-smoothstep(.095,.40,finishParams.w);
    float tiny=1.-smoothstep(.027,.106,finishParams.w);
    float deck=smoothstep(-.22,.80,n.y);
    float panel=smoothstep(.064,.31,paint.g);
    float identification=smoothstep(.03,.53,paint.a);
    vec3 pigment=min(vec3(.95),livery*vec3(1.16,1.31,1.28)+vec3(.05,.053,.049));
    vec3 bright=color*(1.15+.105*deck)+(.063+.083*deck)*panel;
    bright+=vec3(.11,.128,.147)*pow(1.-nv,2.)*panel;
    bright=mix(bright,max(bright,pigment),identification*.65);
    bright=mix(bright,pigment,(.14+.21*tiny)*panel*(.54+.46*deck)+.4*identification);
    bright+=tiny*panel*(.063+.036*deck);
    // Keep the brightest channel of pigmented metal below the bloom knee.
    // Preserve highlights already present from impacts and the environment.
    vec3 limit=max(vec3(.775),color);
    bright=min(bright,limit)+.12*max(bright-limit,vec3(0.));
    color=mix(color,bright,fieldView*(1.-smoothstep(.19,.72,m.r)));
    color=mix(color,vec3(.4,.425,.465),smoothstep(1100.,6100.,dist)*.11);
    // The initial hot glint cools into a smaller copper mark. A stun
    // discharges blue across the edges of the panels instead.
    if (hitPatch.w!=0.) {
        vec3 dp=cameraPos-eye-hitPatch.xyz;
        float h=abs(hitPatch.w);
        float radius=clamp(.46/hitMotion.w,9.,39.)*(1.+.34*tiny);
        float q=dot(dp,dp)/sq(radius);
        float spot=exp2(-q*2.4);
        float metalEdge=.45+.55*pow(1.-nv,1.7);
        vec3 hot=vec3(1.,.19+.51*min(h,1.),.055+.31*h);
        if(hitPatch.w<0.) hot=vec3(.29,.72,1.);
        color+=hot*h*(spot*1.48+exp2(-q*.4)*metalEdge*.71+.17*tiny);
    }
    gl_FragColor=vec4(color,1.);
}
