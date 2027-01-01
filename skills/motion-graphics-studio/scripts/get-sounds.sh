mkdir -p sounds && cd sounds
git clone -q --depth 1 https://github.com/wyzowl/sfx-kit            # 320 studio effects with sync points, CC0
git clone -q --depth 1 --filter=blob:none --no-checkout https://github.com/sgossner/VSCO-2-CE && cd VSCO-2-CE   # recorded orchestra, CC0
git sparse-checkout set --no-cone /LICENSE '/Strings/*Section/*' '!/Strings/*/*izz*' '/Strings/Solo Contrabass/SusVib' /Brass/F*Horn/sus /Brass/Tenor*/s* /Brass/Tuba/sus /Percussion/Timpani && git checkout -q
