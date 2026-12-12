#version 150 compatibility
in vec2 uv;
uniform sampler2D scene;
uniform sampler2D depth;
uniform sampler2D radiance;
uniform float bloom;
uniform float seconds;
uniform mat4 invProj;
uniform mat4 invView;
uniform vec3 cameraPos;
uniform vec2 mapSize;
uniform vec2 pixel;
uniform float clipScale;
uniform float showcase;
uniform float focus;
uniform vec4 wave[6];
uniform int waveCount;

vec3 eyePosition(vec2 coord) {
    float d = textureLod(depth, coord, 0.).r;
    vec4 p = invProj * vec4(2.*coord-1., 1.+clipScale*(d-1.), 1.);
    return p.xyz / max(p.w, 1.e-6);
}

// Use the nearer derivative on each axis so silhouettes don't tilt the
// estimated normal into the background.
vec3 tangent(vec3 p, vec2 delta) {
    vec3 forward = eyePosition(uv+delta) - p;
    vec3 back = p - eyePosition(uv-delta);
    return abs(forward.z) < abs(back.z) ? forward : back;
}

float occlusion(vec3 p) {
    float distanceToEye = -p.z;
    if (distanceToEye > 1650. || distanceToEye <= 0.) return 0.;

    vec3 dx = tangent(p, vec2(pixel.x, 0.));
    vec3 dy = tangent(p, vec2(0., pixel.y));
    vec3 n = cross(dx,dy);
    n *= inversesqrt(max(dot(n,n), 1.e-18));
    // Increase the sampled world radius a little as the camera pulls back
    // from panel seams to entire legs and their contacts with terrain.
    float radius = clamp(4. + .022*distanceToEye, 5., 25.);
    float footprint = max(.0001, 2.*pixel.y*invProj[1][1]*distanceToEye);
    float radiusPixels = clamp(radius/footprint, 3., 55.);
    float noise = fract(52.982 * fract(dot(gl_FragCoord.xy, vec2(.06711056,.00583715))));
    float angle = noise*6.283185;
    vec2 ray = vec2(cos(angle),sin(angle));
    float sum = 0.;
    // Vogel spiral stratified in screen space. Snap to texel centers to
    // preserve the exact projected location of each point sample.
    for (int i=0; i<14; ++i) {
        float t = (float(i)+.5)/14.;
        vec2 offset = round(ray*(1.+radiusPixels*t*t));
        vec3 v = eyePosition(uv+offset*pixel)-p;
        float d2 = max(dot(v,v), .00001);
        float contribution = max(0., dot(n,v)*inversesqrt(d2)-.10);
        sum += contribution*max(0., 1.-d2/(radius*radius));
        ray = mat2(-.737369, .675490, -.675490, -.737369)*ray;
    }
    float fade = 1.-smoothstep(950.,1650.,distanceToEye);
    return min(.52, sum*(2.7/14.))*fade;
}

// The half-resolution radiance image contains bright sources only. The
// three footprints keep the core sharp, the halo round and the streak narrow.
vec3 flare(vec2 at) {
    vec2 d=pixel*4.;
    vec3 core=textureLod(radiance,at,.75).rgb;
    vec3 nearGlow=textureLod(radiance,at+d,2.1).rgb+textureLod(radiance,at-d,2.1).rgb+
                  textureLod(radiance,at+vec2(d.x,-d.y),2.1).rgb+
                  textureLod(radiance,at+vec2(-d.x,d.y),2.1).rgb;
    vec3 veil=textureLod(radiance,at,3.8).rgb+textureLod(radiance,at,4.8).rgb;
    vec3 streak=vec3(0.);
    for(int i=1;i<=4;i++) {
        float r=float(i);
        vec2 offset=vec2(pixel.x*(r*r*3.+5.),0.);
        streak+=(textureLod(radiance,at+offset,1.+r*.23).rgb+
                 textureLod(radiance,at-offset,1.+r*.23).rgb)/(1.+r);
    }
    return .62*core+.27*nearGlow+.87*veil+.32*streak*vec3(.7,.95,1.25);
}

// Directional antialiasing on the scene only. Keep the original sample on
// low-contrast metal and reject samples outside the local brightness range.
float luma(vec3 c) { return dot(c,vec3(.299,.587,.114)); }
vec3 edgeFilter(vec3 center) {
    float nw = luma(textureLod(scene,uv-pixel,0.).rgb);
    float se = luma(textureLod(scene,uv+pixel,0.).rgb);
    float ne = luma(textureLod(scene,uv+vec2(pixel.x,-pixel.y),0.).rgb);
    float sw = luma(textureLod(scene,uv+vec2(-pixel.x,pixel.y),0.).rgb);
    float lo = min(luma(center), min(min(nw,se),min(ne,sw)));
    float hi = max(luma(center), max(max(nw,se),max(ne,sw)));
    if (hi-lo < max(.063,.16*hi)) return center;
    vec2 dir = vec2(sw+se-nw-ne,nw+sw-ne-se);
    float bias = .015 + .03*(nw+ne+sw+se);
    dir = clamp(dir/(min(abs(dir.x),abs(dir.y))+bias),-6.,6.) * pixel;
    vec3 inner = .5*(textureLod(scene,uv-dir/6.,0.).rgb+
                     textureLod(scene,uv+dir/6.,0.).rgb);
    vec3 outer = .5*inner + .25*(textureLod(scene,uv-dir*.5,0.).rgb+
                                  textureLod(scene,uv+dir*.5,0.).rgb);
    return mix(center, luma(outer)<lo || luma(outer)>hi ? inner : outer, .80);
}

// Extend the map coordinate system into empty sky pixels in strategic view.
// Project onto the plane of the arena so the grid follows camera motion.
vec3 chart(vec3 eye) {
    vec3 ray = mat3(invView)*eye;
    vec2 world = cameraPos.xz + ray.xz*cameraPos.y/max(.001,-ray.y);
    vec2 edge = world-clamp(world,vec2(0.),mapSize);
    float halo = exp(-length(edge)/620.);
    float unit = max(1.,cameraPos.y*pixel.y*2.*invProj[1][1]);
    vec2 grid = abs(fract(world/256.+.5)-.5)*256./unit;
    float line = 1.-smoothstep(.05,.95,min(grid.x,grid.y));
    float tick = 1.-smoothstep(1.4,2.3,max(grid.x,grid.y));
    return vec3(.025,.054,.085) + vec3(.13,.33,.42)*(.23*halo+.14*line+.38*tick);
}

void main(){
    vec3 p = eyePosition(uv);
    if (cameraPos.y>650. && textureLod(depth,uv,0.).x>=1.) {
        gl_FragColor=vec4(chart(p),1.);
        return;
    }
    vec3 c = edgeFilter(textureLod(scene,uv,0.).rgb);
    // Expanding pressure displaces the background as hot air passes
    // through it. The narrow leading edge refracts blue slightly farther.
    for(int i=0;i<waveCount;++i){
        vec4 s=wave[i];
        vec2 d=gl_FragCoord.xy-s.xy;
        float r=length(d);
        float reach=s.z*(.35+3.05*sqrt(s.w));
        float k=(r-reach)/max(3.,s.z*.21);
        if (abs(k)<2.8) {
            float weight=(1.-s.w)*exp(-k*k);
            vec2 offset=(d/max(1.,r))*pixel*min(7.,s.z*.19)*weight;
            vec3 bend=textureLod(scene,uv-offset,0.).rgb;
            bend.b=textureLod(scene,uv-offset*1.39,0.).b;
            c=mix(c,bend,weight)+vec3(.11,.16,.20)*weight;
        }
    }
    float shadow = occlusion(p);
    c *= 1.-shadow*vec3(1.,.95,.87);

    // Independent focus for each inspector view. The depth break
    // behind the subject softens the background without softening its armor.
    float blur=showcase*smoothstep(focus*1.36,focus*1.94,-p.z);
    c=mix(c,textureLod(scene,uv,3.35).rgb,blur*.97);
    vec3 world=cameraPos+mat3(invView)*p;
    float height=clamp((world.y-5.)/95.,0.,1.);
    float distanceFog=smoothstep(145.,1650.,-p.z)*(1.-smoothstep(2400.,4500.,cameraPos.y));
    float haze=.5+.5*sin(.014*world.x+.005*world.z+seconds*.21);
    vec3 mist=vec3(.36,.42,.45)+haze*vec3(.12,.071,.038);
    c=mix(c,mist,(.05+.13*haze)*(1.-.7*height)*distanceFog);

    // Copper highlights over cool, ink-blue shadows. Keep faction colors
    // saturated and roll off the extra light, including the horizontal halo.
    float y=dot(c,vec3(.2126,.7152,.0722));
    c=mix(vec3(y),c,.967);
    c+=vec3(-.003,.002,.013)*(1.-y)+vec3(.023,.012,-.014)*y;
    c+=.32*c*(1.-c)*(2.*c-1.);
    c=clamp(c,0.,1.);
    if (bloom>.5) {
        vec3 spread=flare(uv);
        c+=(1.-exp(-spread*mix(.63,.56,showcase)))*(1.-c);
    }
    vec2 corner=uv*2.-1.;
    float shade=smoothstep(.20,2.,dot(corner,corner));
    c*=1.-shade*mix(.13,.28,showcase);
    gl_FragColor=vec4(clamp(c,0.,1.),1.);
}
