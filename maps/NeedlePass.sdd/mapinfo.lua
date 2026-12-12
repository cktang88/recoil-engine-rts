return {
  name="Needle Pass", description="Desert Needle terrain adapted for Caldera Command", mapfile="maps/needlepass.smf",
  author="qray, eronoobos and Caldera Command contributors",
  notDeformable=false, mapHardness=135, gravity=130,
  resources={detailTex="aggregate.png"},
  atmosphere={
    skyColor={0.38,0.50,0.62}, cloudColor={0.94,0.99,1}, fogColor={0.53,0.48,0.44},
    fogStart=0.24, fogEnd=0.93, cloudDensity=0.29,
  },
  lighting={
    sunDir={-0.78,0.52,-0.34},
    groundAmbientColor={0.22,0.32,0.49}, groundDiffuseColor={0.93,0.64,0.47},
    groundSpecularColor={0.22,0.20,0.17}, groundShadowDensity=0.85,
    unitAmbientColor={0.27,0.39,0.54}, unitDiffuseColor={1,0.84,0.66},
    unitSpecularColor={1,0.94,0.89}, unitShadowDensity=0.82,
  },
  teams={[0]={startPos={x=960,z=3072}}, [1]={startPos={x=5184,z=3072}}},
}
