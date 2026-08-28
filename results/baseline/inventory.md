# G1 link/mesh inventory

URDF: `/home/sparkz/wagmi/cad/g1-armor/assets/g1/g1_body29_hand14.urdf`
meshes: `/home/sparkz/wagmi/cad/g1-armor/assets/g1/meshes` 

| link | joint | visual mesh | collision | mass kg | faces | area cm² | wt | extents mm | role |
|---|---|---|---|---|---|---|---|---|---|
| pelvis | None (root) | pelvis.STL | - | 3.813 | 21216 | 800.5 | False | [97.5, 128.9, 150.0] | mostly covered by pelvis_contour_link shell |
| pelvis_contour_link | pelvis_contour_joint (fixed) | pelvis_contour_link.STL | mesh | 0.001 | 36102 | 787.3 | True | [119.6, 135.5, 124.2] | exterior bodywork |
| left_hip_pitch_link | left_hip_pitch_joint (revolute) | left_hip_pitch_link.STL | mesh | 1.35 | 3632 | 529.1 | False | [82.6, 98.8, 117.2] | exterior bodywork |
| left_hip_roll_link | left_hip_roll_joint (revolute) | left_hip_roll_link.STL | mesh | 1.52 | 3842 | 777.0 | True | [106.5, 97.9, 170.6] | exterior bodywork |
| left_hip_yaw_link | left_hip_yaw_joint (revolute) | left_hip_yaw_link.STL | mesh | 1.702 | 5924 | 1363.2 | False | [179.6, 88.7, 226.2] | exterior bodywork |
| left_knee_link | left_knee_joint (revolute) | left_knee_link.STL | mesh | 1.932 | 17096 | 1753.4 | True | [103.8, 71.7, 355.1] | exterior bodywork |
| left_ankle_pitch_link | left_ankle_pitch_joint (revolute) | left_ankle_pitch_link.STL | mesh | 0.074 | 1422 | 39.5 | False | [36.0, 13.0, 37.4] | internal (ankle gimbal block) |
| left_ankle_roll_link | left_ankle_roll_joint (revolute) | left_ankle_roll_link.STL | sphere; sphere; sphere; sphere | 0.608 | 13066 | 912.2 | False | [208.2, 75.6, 59.0] | foot (no foam: sole friction; toe/heel bumper later) |
| right_hip_pitch_link | right_hip_pitch_joint (revolute) | right_hip_pitch_link.STL | mesh | 1.35 | 3624 | 529.1 | False | [82.6, 98.8, 117.2] | exterior bodywork |
| right_hip_roll_link | right_hip_roll_joint (revolute) | right_hip_roll_link.STL | mesh | 1.52 | 3852 | 777.0 | True | [106.5, 97.9, 170.6] | exterior bodywork |
| right_hip_yaw_link | right_hip_yaw_joint (revolute) | right_hip_yaw_link.STL | mesh | 1.702 | 5924 | 1363.2 | False | [179.6, 88.7, 226.2] | exterior bodywork |
| right_knee_link | right_knee_joint (revolute) | right_knee_link.STL | mesh | 1.932 | 17044 | 1753.4 | True | [103.8, 71.7, 355.1] | exterior bodywork |
| right_ankle_pitch_link | right_ankle_pitch_joint (revolute) | right_ankle_pitch_link.STL | mesh | 0.074 | 1422 | 39.5 | False | [36.0, 13.0, 37.4] | internal (ankle gimbal block) |
| right_ankle_roll_link | right_ankle_roll_joint (revolute) | right_ankle_roll_link.STL | sphere; sphere; sphere; sphere | 0.608 | 13074 | 912.2 | False | [208.2, 75.6, 59.0] | foot (no foam: sole friction; toe/heel bumper later) |
| waist_yaw_link | waist_yaw_joint (revolute) | waist_yaw_link_rev_1_0.STL | - | 0.214 | 12398 | 513.2 | False | [84.9, 84.9, 54.2] | internal (inside pelvis/torso gap) |
| waist_roll_link | waist_roll_joint (revolute) | waist_roll_link_rev_1_0.STL | - | 0.086 | 1716 | 30.8 | True | [34.0, 20.0, 24.0] | internal (inside pelvis/torso gap) |
| torso_link | waist_pitch_joint (revolute) | torso_link_rev_1_0.STL | mesh | 6.78 | 51410 | 7528.8 | False | [150.3, 215.4, 320.5] | exterior bodywork |
| logo_link | logo_joint (fixed) | logo_link.STL | mesh | 0.001 | 4866 | 115.1 | False | [149.4, 149.3, 29.2] | cosmetic insert on torso (part of torso shell) |
| head_link | head_joint (fixed) | head_link.STL | mesh | 1.036 | 18654 | 987.9 | True | [140.3, 155.6, 205.8] | exterior bodywork |
| imu_in_torso | imu_in_torso_joint (fixed) |  | - | 0.0 | 0 | 0 | None | None | sensor-frame |
| imu_in_pelvis | imu_in_pelvis_joint (fixed) |  | - | 0.0 | 0 | 0 | None | None | sensor-frame |
| d435_link | d435_joint (fixed) |  | - | 0.0 | 0 | 0 | None | None | sensor-frame |
| mid360_link | mid360_joint (fixed) |  | - | 0.0 | 0 | 0 | None | None | sensor-frame |
| left_shoulder_pitch_link | left_shoulder_pitch_joint (revolute) | left_shoulder_pitch_link.STL | cylinder | 0.718 | 3534 | 252.0 | False | [62.0, 74.5, 90.4] | exterior bodywork |
| left_shoulder_roll_link | left_shoulder_roll_joint (revolute) | left_shoulder_roll_link.STL | cylinder | 0.643 | 8004 | 492.6 | False | [81.2, 72.9, 136.6] | exterior bodywork |
| left_shoulder_yaw_link | left_shoulder_yaw_joint (revolute) | left_shoulder_yaw_link.STL | mesh | 0.734 | 4982 | 660.4 | False | [81.2, 74.5, 145.3] | exterior bodywork |
| left_elbow_link | left_elbow_joint (revolute) | left_elbow_link.STL | mesh | 0.6 | 1774 | 266.4 | False | [129.8, 66.0, 75.2] | exterior bodywork |
| left_wrist_roll_link | left_wrist_roll_joint (revolute) | left_wrist_roll_link.STL | mesh | 0.08544498 | 7122 | 163.8 | True | [56.0, 60.5, 60.0] | wrist gimbal (tight; abrasion skin at most) |
| left_wrist_pitch_link | left_wrist_pitch_joint (revolute) | left_wrist_pitch_link.STL | mesh | 0.48404956 | 1718 | 204.3 | True | [103.0, 57.0, 57.0] | exterior bodywork |
| left_wrist_yaw_link | left_wrist_yaw_joint (revolute) | left_wrist_yaw_link.STL | mesh | 0.08457647 | 6372 | 161.2 | True | [59.5, 53.9, 60.5] | wrist gimbal (tight; abrasion skin at most) |
| left_hand_palm_link | left_hand_palm_joint (fixed) | left_hand_palm_link.STL | mesh | 0.37283854 | 42802 | 436.0 | False | [86.7, 41.7, 87.8] | Dex3 palm (no foam: gripping/contact) |
| left_hand_thumb_0_link | left_hand_thumb_0_joint (revolute) | left_hand_thumb_0_link.STL | mesh | 0.08623657 | 176 | 29.7 | True | [21.6, 28.3, 19.0] | finger (no foam: contact surface) |
| left_hand_thumb_1_link | left_hand_thumb_1_joint (revolute) | left_hand_thumb_1_link.STL | box | 0.0588507 | 9518 | 64.9 | True | [27.3, 61.8, 25.7] | finger (no foam: contact surface) |
| left_hand_thumb_2_link | left_hand_thumb_2_joint (revolute) | left_hand_thumb_2_link.STL | mesh | 0.02030626 | 30434 | 67.0 | True | [17.7, 59.0, 26.0] | finger (no foam: contact surface) |
| left_hand_middle_0_link | left_hand_middle_0_joint (revolute) | left_hand_middle_0_link.STL | mesh | 0.0588507 | 9518 | 64.9 | True | [61.8, 27.3, 25.7] | finger (no foam: contact surface) |
| left_hand_middle_1_link | left_hand_middle_1_joint (revolute) | left_hand_middle_1_link.STL | mesh | 0.02030626 | 30434 | 67.0 | True | [59.0, 17.7, 26.0] | finger (no foam: contact surface) |
| left_hand_index_0_link | left_hand_index_0_joint (revolute) | left_hand_index_0_link.STL | mesh | 0.0588507 | 9518 | 64.9 | True | [61.8, 27.3, 25.7] | finger (no foam: contact surface) |
| left_hand_index_1_link | left_hand_index_1_joint (revolute) | left_hand_index_1_link.STL | mesh | 0.02030626 | 30434 | 67.0 | True | [59.0, 17.7, 26.0] | finger (no foam: contact surface) |
| right_shoulder_pitch_link | right_shoulder_pitch_joint (revolute) | right_shoulder_pitch_link.STL | cylinder | 0.718 | 3534 | 252.0 | False | [62.0, 74.5, 90.4] | exterior bodywork |
| right_shoulder_roll_link | right_shoulder_roll_joint (revolute) | right_shoulder_roll_link.STL | cylinder | 0.643 | 8036 | 492.6 | False | [81.2, 72.9, 136.6] | exterior bodywork |
| right_shoulder_yaw_link | right_shoulder_yaw_joint (revolute) | right_shoulder_yaw_link.STL | mesh | 0.734 | 4998 | 660.4 | False | [81.2, 74.5, 145.3] | exterior bodywork |
| right_elbow_link | right_elbow_joint (revolute) | right_elbow_link.STL | mesh | 0.6 | 1774 | 266.4 | True | [129.8, 66.0, 75.2] | exterior bodywork |
| right_wrist_roll_link | right_wrist_roll_joint (revolute) | right_wrist_roll_link.STL | mesh | 0.08544498 | 7120 | 163.8 | True | [56.0, 60.5, 60.0] | wrist gimbal (tight; abrasion skin at most) |
| right_wrist_pitch_link | right_wrist_pitch_joint (revolute) | right_wrist_pitch_link.STL | mesh | 0.48404956 | 1590 | 204.3 | True | [103.0, 57.0, 57.0] | exterior bodywork |
| right_wrist_yaw_link | right_wrist_yaw_joint (revolute) | right_wrist_yaw_link.STL | mesh | 0.08457647 | 6828 | 161.2 | False | [59.5, 53.9, 60.5] | wrist gimbal (tight; abrasion skin at most) |
| right_hand_palm_link | right_hand_palm_joint (fixed) | right_hand_palm_link.STL | mesh | 0.37283854 | 42802 | 436.0 | False | [86.7, 41.7, 87.8] | Dex3 palm (no foam: gripping/contact) |
| right_hand_thumb_0_link | right_hand_thumb_0_joint (revolute) | right_hand_thumb_0_link.STL | mesh | 0.08623657 | 176 | 29.7 | True | [21.6, 28.3, 19.0] | finger (no foam: contact surface) |
| right_hand_thumb_1_link | right_hand_thumb_1_joint (revolute) | right_hand_thumb_1_link.STL | box | 0.0588507 | 9518 | 64.9 | True | [27.3, 61.8, 25.7] | finger (no foam: contact surface) |
| right_hand_thumb_2_link | right_hand_thumb_2_joint (revolute) | right_hand_thumb_2_link.STL | mesh | 0.02030626 | 30434 | 67.0 | True | [17.7, 59.0, 26.0] | finger (no foam: contact surface) |
| right_hand_middle_0_link | right_hand_middle_0_joint (revolute) | right_hand_middle_0_link.STL | mesh | 0.0588507 | 9518 | 64.9 | True | [61.8, 27.3, 25.7] | finger (no foam: contact surface) |
| right_hand_middle_1_link | right_hand_middle_1_joint (revolute) | right_hand_middle_1_link.STL | mesh | 0.02030626 | 30434 | 67.0 | True | [59.0, 17.7, 26.0] | finger (no foam: contact surface) |
| right_hand_index_0_link | right_hand_index_0_joint (revolute) | right_hand_index_0_link.STL | mesh | 0.0588507 | 9518 | 64.9 | True | [61.8, 27.3, 25.7] | finger (no foam: contact surface) |
| right_hand_index_1_link | right_hand_index_1_joint (revolute) | right_hand_index_1_link.STL | mesh | 0.02030626 | 30434 | 67.0 | True | [59.0, 17.7, 26.0] | finger (no foam: contact surface) |

## Joints

| joint | type | parent → child | axis | lower° | upper° |
|---|---|---|---|---|---|
| pelvis_contour_joint | fixed | pelvis → pelvis_contour_link | None | None | None |
| left_hip_pitch_joint | revolute | pelvis → left_hip_pitch_link | [0.0, 1.0, 0.0] | -145.0 | 165.0 |
| left_hip_roll_joint | revolute | left_hip_pitch_link → left_hip_roll_link | [1.0, 0.0, 0.0] | -30.0 | 170.0 |
| left_hip_yaw_joint | revolute | left_hip_roll_link → left_hip_yaw_link | [0.0, 0.0, 1.0] | -158.0 | 158.0 |
| left_knee_joint | revolute | left_hip_yaw_link → left_knee_link | [0.0, 1.0, 0.0] | -5.0 | 165.0 |
| left_ankle_pitch_joint | revolute | left_knee_link → left_ankle_pitch_link | [0.0, 1.0, 0.0] | -50.0 | 30.0 |
| left_ankle_roll_joint | revolute | left_ankle_pitch_link → left_ankle_roll_link | [1.0, 0.0, 0.0] | -15.0 | 15.0 |
| right_hip_pitch_joint | revolute | pelvis → right_hip_pitch_link | [0.0, 1.0, 0.0] | -145.0 | 165.0 |
| right_hip_roll_joint | revolute | right_hip_pitch_link → right_hip_roll_link | [1.0, 0.0, 0.0] | -170.0 | 30.0 |
| right_hip_yaw_joint | revolute | right_hip_roll_link → right_hip_yaw_link | [0.0, 0.0, 1.0] | -158.0 | 158.0 |
| right_knee_joint | revolute | right_hip_yaw_link → right_knee_link | [0.0, 1.0, 0.0] | -5.0 | 165.0 |
| right_ankle_pitch_joint | revolute | right_knee_link → right_ankle_pitch_link | [0.0, 1.0, 0.0] | -50.0 | 30.0 |
| right_ankle_roll_joint | revolute | right_ankle_pitch_link → right_ankle_roll_link | [1.0, 0.0, 0.0] | -15.0 | 15.0 |
| waist_yaw_joint | revolute | pelvis → waist_yaw_link | [0.0, 0.0, 1.0] | -150.0 | 150.0 |
| waist_roll_joint | revolute | waist_yaw_link → waist_roll_link | [1.0, 0.0, 0.0] | -29.79 | 29.79 |
| waist_pitch_joint | revolute | waist_roll_link → torso_link | [0.0, 1.0, 0.0] | -29.79 | 29.79 |
| logo_joint | fixed | torso_link → logo_link | None | None | None |
| head_joint | fixed | torso_link → head_link | None | None | None |
| imu_in_torso_joint | fixed | torso_link → imu_in_torso | None | None | None |
| imu_in_pelvis_joint | fixed | pelvis → imu_in_pelvis | None | None | None |
| d435_joint | fixed | torso_link → d435_link | None | None | None |
| mid360_joint | fixed | torso_link → mid360_link | None | None | None |
| left_shoulder_pitch_joint | revolute | torso_link → left_shoulder_pitch_link | [0.0, 1.0, 0.0] | -177.0 | 153.0 |
| left_shoulder_roll_joint | revolute | left_shoulder_pitch_link → left_shoulder_roll_link | [1.0, 0.0, 0.0] | -91.0 | 129.0 |
| left_shoulder_yaw_joint | revolute | left_shoulder_roll_link → left_shoulder_yaw_link | [0.0, 0.0, 1.0] | -150.0 | 150.0 |
| left_elbow_joint | revolute | left_shoulder_yaw_link → left_elbow_link | [0.0, 1.0, 0.0] | -60.0 | 120.0 |
| left_wrist_roll_joint | revolute | left_elbow_link → left_wrist_roll_link | [1.0, 0.0, 0.0] | -113.0 | 113.0 |
| left_wrist_pitch_joint | revolute | left_wrist_roll_link → left_wrist_pitch_link | [0.0, 1.0, 0.0] | -92.5 | 92.5 |
| left_wrist_yaw_joint | revolute | left_wrist_pitch_link → left_wrist_yaw_link | [0.0, 0.0, 1.0] | -92.5 | 92.5 |
| left_hand_palm_joint | fixed | left_wrist_yaw_link → left_hand_palm_link | None | None | None |
| left_hand_thumb_0_joint | revolute | left_hand_palm_link → left_hand_thumb_0_link | [0.0, 1.0, 0.0] | -60.0 | 60.0 |
| left_hand_thumb_1_joint | revolute | left_hand_thumb_0_link → left_hand_thumb_1_link | [0.0, 0.0, 1.0] | -41.5 | 60.0 |
| left_hand_thumb_2_joint | revolute | left_hand_thumb_1_link → left_hand_thumb_2_link | [0.0, 0.0, 1.0] | 0.0 | 100.0 |
| left_hand_middle_0_joint | revolute | left_hand_palm_link → left_hand_middle_0_link | [0.0, 0.0, 1.0] | -90.0 | 0.0 |
| left_hand_middle_1_joint | revolute | left_hand_middle_0_link → left_hand_middle_1_link | [0.0, 0.0, 1.0] | -100.0 | 0.0 |
| left_hand_index_0_joint | revolute | left_hand_palm_link → left_hand_index_0_link | [0.0, 0.0, 1.0] | -90.0 | 0.0 |
| left_hand_index_1_joint | revolute | left_hand_index_0_link → left_hand_index_1_link | [0.0, 0.0, 1.0] | -100.0 | 0.0 |
| right_shoulder_pitch_joint | revolute | torso_link → right_shoulder_pitch_link | [0.0, 1.0, 0.0] | -177.0 | 153.0 |
| right_shoulder_roll_joint | revolute | right_shoulder_pitch_link → right_shoulder_roll_link | [1.0, 0.0, 0.0] | -129.0 | 91.0 |
| right_shoulder_yaw_joint | revolute | right_shoulder_roll_link → right_shoulder_yaw_link | [0.0, 0.0, 1.0] | -150.0 | 150.0 |
| right_elbow_joint | revolute | right_shoulder_yaw_link → right_elbow_link | [0.0, 1.0, 0.0] | -60.0 | 120.0 |
| right_wrist_roll_joint | revolute | right_elbow_link → right_wrist_roll_link | [1.0, 0.0, 0.0] | -113.0 | 113.0 |
| right_wrist_pitch_joint | revolute | right_wrist_roll_link → right_wrist_pitch_link | [0.0, 1.0, 0.0] | -92.5 | 92.5 |
| right_wrist_yaw_joint | revolute | right_wrist_pitch_link → right_wrist_yaw_link | [0.0, 0.0, 1.0] | -92.5 | 92.5 |
| right_hand_palm_joint | fixed | right_wrist_yaw_link → right_hand_palm_link | None | None | None |
| right_hand_thumb_0_joint | revolute | right_hand_palm_link → right_hand_thumb_0_link | [0.0, 1.0, 0.0] | -60.0 | 60.0 |
| right_hand_thumb_1_joint | revolute | right_hand_thumb_0_link → right_hand_thumb_1_link | [0.0, 0.0, 1.0] | -60.0 | 41.5 |
| right_hand_thumb_2_joint | revolute | right_hand_thumb_1_link → right_hand_thumb_2_link | [0.0, 0.0, 1.0] | -100.0 | 0.0 |
| right_hand_middle_0_joint | revolute | right_hand_palm_link → right_hand_middle_0_link | [0.0, 0.0, 1.0] | 0.0 | 90.0 |
| right_hand_middle_1_joint | revolute | right_hand_middle_0_link → right_hand_middle_1_link | [0.0, 0.0, 1.0] | 0.0 | 100.0 |
| right_hand_index_0_joint | revolute | right_hand_palm_link → right_hand_index_0_link | [0.0, 0.0, 1.0] | 0.0 | 90.0 |
| right_hand_index_1_joint | revolute | right_hand_index_0_link → right_hand_index_1_link | [0.0, 0.0, 1.0] | 0.0 | 100.0 |
