return {
  name="Rime Shelf", description="An ice shelf split by a broken mountain spine",
  mapfile="maps/rimeshelf.smf", author="Perrold and Caldera Command contributors",
  notDeformable=false, mapHardness=135, gravity=130,
  resources={detailTex="aggregate.png"},
  atmosphere={
    skyColor={0.20,0.37,0.54}, cloudColor={0.93,0.96,1}, fogColor={0.55,0.67,0.78},
    fogStart=0.33, fogEnd=0.98, cloudDensity=0.38,
  },
  lighting={
    sunDir={-0.73,0.57,-0.36},
    groundAmbientColor={0.31,0.38,0.46}, groundDiffuseColor={0.80,0.74,0.68},
    groundSpecularColor={0.31,0.37,0.42}, groundShadowDensity=0.83,
    unitAmbientColor={0.32,0.39,0.51}, unitDiffuseColor={1,0.87,0.69},
    unitSpecularColor={1,0.97,0.89}, unitShadowDensity=0.83,
  },
  teams={[0]={startPos={x=1920,z=6144}}, [1]={startPos={x=10368,z=6144}}},
}
