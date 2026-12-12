return {
  name="Copper Divide", description="Canyon passes and a dry river through terraced copper cliffs",
  mapfile="maps/copperdivide.smf", author="Springen contributors and Caldera Command contributors",
  notDeformable=false, mapHardness=135, gravity=130,
  resources={detailTex="aggregate.png"},
  atmosphere={
    skyColor={0.31,0.45,0.61}, cloudColor={0.97,0.95,0.87}, fogColor={0.55,0.45,0.40},
    fogStart=0.29, fogEnd=0.97, cloudDensity=0.24,
  },
  lighting={
    sunDir={-0.73,0.57,-0.36},
    groundAmbientColor={0.28,0.35,0.43}, groundDiffuseColor={0.87,0.72,0.60},
    groundSpecularColor={0.23,0.22,0.19}, groundShadowDensity=0.84,
    unitAmbientColor={0.29,0.40,0.55}, unitDiffuseColor={1,0.86,0.70},
    unitSpecularColor={1,0.94,0.88}, unitShadowDensity=0.81,
  },
  teams={[0]={startPos={x=1920,z=6144}}, [1]={startPos={x=10368,z=6144}}},
}
