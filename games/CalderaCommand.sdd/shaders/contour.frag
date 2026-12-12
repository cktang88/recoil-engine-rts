#version 150 compatibility
uniform sampler2D ground;
uniform sampler2D hulls;
uniform mat4 invProj;
uniform float clipScale;
uniform vec2 pixel;

// Both copies use the same 24-bit quantization. Only visible hull fragments
// can change the stored depth between the two passes.
float mask(vec2 uv) {
    return texture(hulls,uv).r < texture(ground,uv).r ? 1. : 0.;
}
void main(){
    vec2 uv=gl_FragCoord.xy*pixel;
    vec2 stepUV=pixel*clamp(floor(.5+1./(pixel.y*1000.)),1.,3.);
    float body=mask(uv);
    float around=mask(uv+vec2(stepUV.x,0.))+mask(uv-vec2(stepUV.x,0.))
                +mask(uv+vec2(0.,stepUV.y))+mask(uv-vec2(0.,stepUV.y));
    float edge=abs(around-4.*body);
    if(edge<.5) discard;
    float depth=texture(hulls,uv).r;
    vec4 eye=invProj*vec4(uv*2.-1.,1.+clipScale*(depth-1.),1.);
    float strength=smoothstep(240.,820.,-eye.z/max(eye.w,1.e-6));
    // A narrow dark border against light terrain and a pale inner edge
    // against asphalt. Fade both away on close approach.
    gl_FragColor=body>.5 ? vec4(.87,.92,.94,strength*(.123+.044*edge))
                         : vec4(.012,.017,.023,strength*min(.75,.36+.13*edge));
}
