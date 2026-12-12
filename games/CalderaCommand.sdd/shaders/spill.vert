#version 150 compatibility
out vec4 source;
out vec4 flux;
out vec2 wave;
void main() {
    // A conservative screen rectangle around each point-light sphere.
    // When the camera is inside it the whole screen can be affected.
    vec4 world = gl_MultiTexCoord0;
    vec3 view = (gl_ModelViewMatrix * vec4(world.xyz,1.)).xyz;
    source = vec4(view,world.w);
    flux = gl_MultiTexCoord1;
    wave = gl_MultiTexCoord2.xy;
    vec2 bound = gl_Vertex.xy;
    if (-view.z>world.w) {
        vec2 focal = vec2(gl_ProjectionMatrix[0][0],gl_ProjectionMatrix[1][1]);
        vec2 at = view.xy*focal/(-view.z);
        vec2 radius = (focal+abs(at))*world.w / (-view.z-world.w);
        bound = clamp(at+bound*radius,-1.,1.);
    }
    gl_Position = vec4(bound,0.,1.);
}
