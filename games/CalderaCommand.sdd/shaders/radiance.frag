#version 150 compatibility
in vec2 uv;
uniform sampler2D scene;
uniform vec2 pixel;

// Extract before averaging. A subpixel running light should survive the first
// downsample, even against black tread rubber or dark panel seams.
vec3 extractLight(vec2 at) {
    vec3 c=textureLod(scene,at,0.).rgb;
    float high=max(max(c.r,c.g),c.b);
    float low=min(min(c.r,c.g),c.b);
    float chroma=high-low;
    float onset=smoothstep(.74,.99,high);
    float white=smoothstep(.87,1.,low);
    float luminous=onset*(.085+1.65*chroma*chroma)+.49*white;
    return min(vec3(1.),c*c*c*luminous);
}
void main() {
    vec2 d=pixel*.5;
    vec3 light=extractLight(uv+d)+extractLight(uv-d)+
               extractLight(uv+vec2(-d.x,d.y))+extractLight(uv+vec2(d.x,-d.y));
    gl_FragColor=vec4(.25*light,1.);
}
