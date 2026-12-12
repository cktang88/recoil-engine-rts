#version 150 compatibility
uniform sampler2D terrain;
uniform mat4 invProj;
uniform mat4 invView;
uniform vec2 pixel;
uniform float clipScale;
uniform float seconds;
in vec4 source; // eye-space center, radius
in vec4 flux;   // lamp color, power
in vec2 wave;   // mode and age
float band(float r, float width) {
    float halfPixel=max(.001,fwidth(r)*.65);
    return 1.-smoothstep(max(0.,width-halfPixel),width+halfPixel,abs(r));
}
void main() {
    vec2 uv = gl_FragCoord.xy*pixel;
    float d=texture(terrain,uv).x;
    vec4 h=invProj*vec4(uv*2.-1.,1.+clipScale*(d-1.),1.);
    vec3 rel=(h.xyz/max(.000001,h.w)-source.xyz)/source.w;
    float q=dot(rel,rel);
    if (q>=1.) discard;
    float light=(1.-q)*(1.-q)/(.24+5.*q);
    float power=.51*(1.-exp(-1.17*flux.w*light));
    if(wave.x>0.) {
        vec3 world=mat3(invView)*rel;
        float r=length(world.xz);
        power+=band(r-(.1+.84*wave.y),.018)*(.19-wave.y*.18);
    }
    gl_FragColor=vec4(flux.rgb*power,0.);
}
