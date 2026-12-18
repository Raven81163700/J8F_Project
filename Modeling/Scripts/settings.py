"""Editable appearance settings. All dimensions describe this art asset, not real hardware."""
from pathlib import Path
import os
BASE=Path(__file__).resolve().parents[2]
CACHE=Path(os.environ.get('J8_WORK',str(BASE/'Modeling'/'BuildCache'))).resolve()
CACHE.mkdir(exist_ok=True,parents=True)
LENGTH,SPAN,HEIGHT=21.52,9.34,5.41
SHIFT=LENGTH/2
ATLAS_SIZE={'Body':4096,'Flight':4096,'Fairing':4096,'Tail':4096,'Hotmetal':2048,'Gear':2048,'Cabin':2048,'Trim':2048,'Glass':512}
# diffuse sRGB, metallic, perceptual roughness
SURFACES={
 'paint':('AFBBC4',.045,.47),'wing':('B1BDC5',.04,.49),'pale':('BEC8CE',.05,.46),'smoke':('95A3AB',.08,.51),'darkpaint':('63737B',.14,.53),'spine':('A6B2BD',.05,.48),
 'cone':('1E2027',.03,.3),'ceramic':('36404A',.17,.44),'green':('28533D',.18,.45),'olive':('345A45',.18,.48),'red':('B92220',.04,.42),'yellow':('EBA229',.05,.43),'gold':('F8BE53',.1,.41),'lampred':('D72218',.21,.21),'lampteal':('36AE94',.21,.21),'light':('F1EED2',.47,.19),
 'panel':('354049',.23,.51),'dark':('232B31',.25,.52),'seam':('4B565E',.1,.64),'rubber':('222529',.0,.78),'tread':('181B1F',.01,.73),'seal':('171C22',.0,.64),'black':('0A0F13',.0,.81),'void':('050708',.0,.92),
 'alloy':('909799',.83,.4),'metal':('808485',.84,.38),'iron':('575C60',.8,.46),'blueiron':('474951',.76,.49),'brass':('A88650',.72,.34),'nickel':('B1B5AC',.86,.31),'chrome':('C7CBCF',.96,.20),'burnt':('6B6059',.85,.46),'heated':('59575B',.84,.42),'belly':('818C90',.59,.49),'inner':('2A2626',.68,.72),'carbon':('1A191A',.34,.79),
 'strut':('BBC0BF',.31,.43),'whitish':('CED3CF',.2,.49),'bay':('808C8E',.26,.55),'well':('4B575A',.34,.62),'hub':('305943',.35,.47),'hubdark':('213F32',.31,.6),
 'glass':('8DAFB7',.12,.102),'tint':('6A979F',.2,.18),'cloth':('67674D',.0,.87),'cushion':('384034',.0,.76),'belt':('B2AC87',.01,.71),'seat':('353A3E',.39,.56),'console':('47565D',.21,.47),'face':('1B2429',.16,.4),'screen':('11272A',.16,.21),'hook':('927353',.55,.51),'buck':('97978B',.64,.49),'cord':('485045',.09,.65),'mark':('D3D7CC',.04,.53)
}
GROUPS={
'Fuselage':'01  Fuselage','Nose':'02  Nose','Canopy':'03  Canopy','Cockpit':'04  Cockpit','Left_Wing':'05  Left Wing','Right_Wing':'06  Right Wing','Vertical_Tail':'07  Vertical Tail','Horizontal_Tail':'08  Horizontal Tail','Air_Intakes':'09  Air Intakes','Engine_Exterior':'10  Engine Exterior','Landing_Gear':'11  Landing Gear','Control_Surfaces':'12  Control Surfaces','Antennas':'13  Exterior Trim','Surface_Details':'14  Surface Details','External_Markers':'15  Markings'}
