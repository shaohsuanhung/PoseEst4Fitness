# What's inside the pose_landmarks.josnl

## Level 1
* frame idx
* image_w
* event 
* pose_idx
* image_h
* orientation
* landmarks (This is want we looking for in this study!)
* camera
* timestamp
* ts_ms


## Leve 2 (what's the structure under landmarks?)
For each landmark, we have (1) type, (2) position x,y,z, and (3) inFrameLikelihood

可能的排列組合為：

```json
[
{'type': 'MLKPoseLandmarkType(_rawValue: Nose)', 'position': {'y': 169.72645568847656, 'z': -863.166015625, 'x': 341.3592529296875}, 'inFrameLikelihood': 0.9958821535110474}, 

{'position': {'y': 154.53860473632812, 'z': -710.5567016601562, 'x': 384.0710754394531}, 'inFrameLikelihood': 0.8469578623771667, 'type': 'MLKPoseLandmarkType(_rawValue: MouthLeft)'}, 

{'type': 'MLKPoseLandmarkType(_rawValue: RightAnkle)', 'inFrameLikelihood': 0.0006512682302854955, 'position': {'y': 256.8197326660156, 'x': 860.948974609375, 'z': 221.6237030029297}}, 

{'inFrameLikelihood': 0.0007350448868237436, 'type': 'MLKPoseLandmarkType(_rawValue: RightKnee)', 'position': {'z': -41.73670196533203, 'x': 709.3914794921875, 'y': 306.3348083496094}},

{'inFrameLikelihood': 0.0005976693937554955, 'type': 'MLKPoseLandmarkType(_rawValue: LeftKnee)', 'position': {'y': 140.73924255371094, 'z': -160.6285858154297, 'x': 701.3753051757812}}, 

{'inFrameLikelihood': 0.01971912756562233, 'position': {'z': -947.73291015625, 'x': 413.19464111328125, 'y': 300.2928771972656}, 'type': 'MLKPoseLandmarkType(_rawValue: RightWrist)'}, 

{'type': 'MLKPoseLandmarkType(_rawValue: LeftEyeOuter)', 'inFrameLikelihood': 0.9885804057121277, 'position': {'x': 318.11138916015625, 'z': -804.843994140625, 'y': 126.187744140625}}, 

{'position': {'z': -472.4084167480469, 'y': 116.61148071289062, 'x': 469.43292236328125}, 'type': 'MLKPoseLandmarkType(_rawValue: LeftElbow)', 'inFrameLikelihood': 0.006718870252370834}, 

{'type': 'MLKPoseLandmarkType(_rawValue: LeftHeel)', 'position': {'z': 266.3372497558594, 'y': 205.37213134765625, 'x': 967.7396240234375}, 'inFrameLikelihood': 0.000374095601728186}, 

{'type': 'MLKPoseLandmarkType(_rawValue: RightElbow)', 'position': {'y': 353.6558532714844, 'z': -593.4266357421875, 'x': 502.85260009765625}, 'inFrameLikelihood': 0.007518718484789133},

 {'type': 'MLKPoseLandmarkType(_rawValue: LeftAnkle)', 'inFrameLikelihood': 0.00029137005913071334, 'position': {'z': 233.4096221923828, 'x': 920.9330444335938, 'y': 199.1092529296875}},
 
{'type': 'MLKPoseLandmarkType(_rawValue: RightIndexFinger)', 'position': {'y': 305.7982177734375, 'x': 383.0555419921875, 'z': -984.6702880859375}, 'inFrameLikelihood': 0.05165378004312515}, 

{'position': {'y': 118.01419067382812, 'z': -426.23681640625, 'x': 340.1752624511719}, 'inFrameLikelihood': 0.9788343906402588, 'type': 'MLKPoseLandmarkType(_rawValue: LeftEar)'}, 

{'type': 'MLKPoseLandmarkType(_rawValue: LeftEye)', 'position': {'x': 314.5518493652344, 'y': 139.95643615722656, 'z': -804.843994140625}, 'inFrameLikelihood': 0.9907320141792297}, 

{'position': {'x': 406.4695129394531, 'z': -651.7486572265625, 'y': 229.69021606445312}, 'inFrameLikelihood': 0.018404889851808548, 'type': 'MLKPoseLandmarkType(_rawValue: LeftPinkyFinger)'}, 

{'type': 'MLKPoseLandmarkType(_rawValue: LeftEyeInner)', 'inFrameLikelihood': 0.9925393462181091, 'position': {'x': 311.06121826171875, 'y': 153.44248962402344, 'z': -804.843994140625}}, 

{'type': 'MLKPoseLandmarkType(_rawValue: RightEar)', 'inFrameLikelihood': 0.9912548065185547, 'position': {'x': 326.3870849609375, 'y': 248.43223571777344, 'z': -477.2685852050781}}, 

{'inFrameLikelihood': 0.993854820728302, 'type': 'MLKPoseLandmarkType(_rawValue: RightEyeOuter)', 'position': {'y': 219.66441345214844, 'x': 303.0343933105469, 'z': -815.0503540039062}}, {'position': {'x': 303.9030456542969, 'y': 189.50392150878906, 'z': -814.5643310546875}, 'inFrameLikelihood': 0.9946150183677673, 'type': 'MLKPoseLandmarkType(_rawValue: RightEyeInner)'},

{'type': 'MLKPoseLandmarkType(_rawValue: RightThumb)', 'position': {'x': 389.6502990722656, 'y': 304.0687561035156, 'z': -954.0512084960938}, 'inFrameLikelihood': 0.03676946833729744}, 

{'position': {'x': 404.1335754394531, 'y': 230.73141479492188, 'z': -627.4478149414062}, 'inFrameLikelihood': 0.022371459752321243, 'type': 'MLKPoseLandmarkType(_rawValue: LeftIndexFinger)'}, 

{'type': 'MLKPoseLandmarkType(_rawValue: LeftThumb)', 'position': {'x': 409.189697265625, 'y': 231.89646911621094, 'z': -606.549072265625}, 'inFrameLikelihood': 0.01578455977141857}, 

{'type': 'MLKPoseLandmarkType(_rawValue: RightHip)', 'position': {'z': 56.49946594238281, 'x': 907.3765258789062, 'y': 267.9522705078125}, 'inFrameLikelihood': 2.586742994026281e-05}, 

{'type': 'MLKPoseLandmarkType(_rawValue: RightPinkyFinger)', 'position': {'z': -1007.9990234375, 'x': 382.38836669921875, 'y': 305.657470703125}, 'inFrameLikelihood': 0.043204035609960556}, 

{'position': {'y': 218.13926696777344, 'x': 939.8245239257812, 'z': 125.02784729003906}, 'type': 'MLKPoseLandmarkType(_rawValue: LeftToe)', 'inFrameLikelihood': 0.0008592476369813085}, 

{'inFrameLikelihood': 0.0012644219677895308, 'position': {'x': 855.8446655273438, 'z': 68.28536987304688, 'y': 289.98907470703125}, 'type': 'MLKPoseLandmarkType(_rawValue: RightToe)'}, 

{'type': 'MLKPoseLandmarkType(_rawValue: LeftHip)', 'inFrameLikelihood': 2.355261858610902e-05, 'position': {'y': 110.95333862304688, 'x': 906.355224609375, 'z': -55.58818054199219}}, 

{'inFrameLikelihood': 0.9944880604743958, 'position': {'z': -814.5643310546875, 'x': 302.7879638671875, 'y': 204.29393005371094}, 'type': 'MLKPoseLandmarkType(_rawValue: RightEye)'}, 

{'type': 'MLKPoseLandmarkType(_rawValue: MouthRight)', 'inFrameLikelihood': 0.8994751572608948, 'position': {'y': 202.86351013183594, 'z': -725.6231689453125, 'x': 379.34796142578125}}, 

{'position': {'x': 412.62432861328125, 'y': 203.78076171875, 'z': -609.951171875}, 'inFrameLikelihood': 0.009412589482963085, 'type': 'MLKPoseLandmarkType(_rawValue: LeftWrist)'}, 


{'type': 'MLKPoseLandmarkType(_rawValue: LeftShoulder)', 'inFrameLikelihood': 0.05399883911013603, 'position': {'z': -297.1993408203125, 'y': 87.54727172851562, 'x': 462.0758972167969}}, 

{'type': 'MLKPoseLandmarkType(_rawValue: RightHeel)', 'position': {'x': 895.6239624023438, 'z': 245.19552612304688, 'y': 241.9594268798828}, 'inFrameLikelihood': 0.0008492456399835646}, 

{'type': 'MLKPoseLandmarkType(_rawValue: RightShoulder)', 'position': {'x': 465.5321044921875, 'y': 333.2140197753906, 'z': -262.4491271972656}, 'inFrameLikelihood': 0.13741667568683624}]
```