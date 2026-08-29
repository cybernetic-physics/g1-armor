# Clearance summary (raw geometry, m→mm) against rigid links (hands/fingers tracked separately in clearance.npz `dh`). allowed t = (d − 2 − 2 mm)/2 (both sides padded)


## pose set: canon

| link | area cm² | min mm | p05 mm | median mm | worst vs | worst pose | area frac allowed 0 / 1.59 / 3.18 / 6.35 |
|---|---|---|---|---|---|---|---|
| pelvis | 800.5 | 0.1 | 0.8 | 21.0 | left_hip_pitch_link | canon:kick_back_L | 0.25 / 0.028 / 0.078 / 0.644 |
| pelvis_contour_link | 787.3 | 2.0 | 5.9 | 37.3 | left_hip_roll_link | canon:high_knee_L | 0.067 / 0.03 / 0.07 / 0.833 |
| left_hip_pitch_link | 529.1 | 0.1 | 1.0 | 18.5 | pelvis | canon:bow_squat | 0.267 / 0.044 / 0.108 / 0.58 |
| left_hip_roll_link | 777.0 | 0.4 | 1.6 | 18.0 | left_hip_pitch_link | canon:waist_twist_R | 0.296 / 0.043 / 0.122 / 0.538 |
| left_hip_yaw_link | 1363.2 | 0.1 | 1.3 | 15.8 | left_hip_roll_link | canon:deep_squat | 0.267 / 0.064 / 0.229 / 0.441 |
| left_knee_link | 1753.4 | 0.3 | 1.7 | 40.0 | left_hip_yaw_link | canon:deep_squat | 0.104 / 0.02 / 0.051 / 0.825 |
| left_ankle_pitch_link | 39.5 | 0.6 | 1.3 | 4.3 | left_ankle_roll_link | canon:kick_back_L | 0.718 / 0.228 / 0.054 / 0.0 |
| left_ankle_roll_link | 912.2 | 0.5 | 6.8 | 31.2 | left_knee_link | canon:kick_back_L | 0.019 / 0.041 / 0.058 / 0.882 |
| right_hip_pitch_link | 529.1 | 0.1 | 0.9 | 18.2 | pelvis | canon:waist_twist_R | 0.262 / 0.04 / 0.127 / 0.571 |
| right_hip_roll_link | 777.0 | 0.2 | 1.7 | 17.7 | right_hip_yaw_link | canon:deep_squat | 0.285 / 0.052 / 0.133 / 0.53 |
| right_hip_yaw_link | 1363.2 | 0.2 | 1.4 | 16.5 | right_hip_roll_link | canon:deep_squat | 0.239 / 0.068 / 0.237 / 0.456 |
| right_knee_link | 1753.4 | 0.1 | 1.8 | 40.0 | right_ankle_roll_link | canon:deep_squat | 0.097 / 0.021 / 0.056 / 0.827 |
| right_ankle_pitch_link | 39.5 | 0.3 | 1.3 | 4.5 | right_ankle_roll_link | canon:bow_squat | 0.735 / 0.265 / 0.0 / 0.0 |
| right_ankle_roll_link | 912.2 | 1.0 | 6.6 | 31.3 | right_ankle_pitch_link | canon:waist_twist_R | 0.019 / 0.044 / 0.059 / 0.877 |
| waist_yaw_link | 513.2 | 0.5 | 1.1 | 9.2 | pelvis | canon:elbows_full_flex | 0.442 / 0.124 / 0.358 / 0.076 |
| waist_roll_link | 30.8 | 1.1 | 1.3 | 3.0 | waist_yaw_link | canon:waist_twist_R | 0.8 / 0.2 / 0.0 / 0.0 |
| torso_link | 7528.8 | 1.2 | 10.4 | 40.0 | right_shoulder_pitch_link | canon:arms_back | 0.021 / 0.016 / 0.021 / 0.943 |
| head_link | 987.9 | 15.6 | 35.0 | 40.0 | right_shoulder_pitch_link | canon:bow_squat | 0.0 / 0.0 / 0.0 / 1.0 |
| left_shoulder_pitch_link | 252.0 | 0.3 | 0.6 | 4.1 | left_shoulder_roll_link | canon:hands_on_thighs | 0.63 / 0.12 / 0.128 / 0.123 |
| left_shoulder_roll_link | 492.6 | 0.1 | 0.5 | 5.7 | left_shoulder_pitch_link | canon:hands_on_thighs | 0.633 / 0.133 / 0.157 / 0.077 |
| left_shoulder_yaw_link | 660.4 | 0.2 | 0.8 | 10.4 | left_elbow_link | canon:bow_squat | 0.326 / 0.163 / 0.126 / 0.384 |
| left_elbow_link | 266.4 | 0.1 | 0.7 | 12.7 | left_shoulder_yaw_link | canon:bow_squat | 0.374 / 0.099 / 0.172 / 0.356 |
| left_wrist_roll_link | 163.8 | 0.7 | 1.2 | 3.7 | left_elbow_link | canon:arms_back | 0.716 / 0.046 / 0.103 / 0.136 |
| left_wrist_pitch_link | 204.3 | 0.5 | 2.2 | 22.7 | left_hip_roll_link | canon:high_knee_L | 0.146 / 0.085 / 0.144 / 0.624 |
| left_wrist_yaw_link | 161.2 | 0.8 | 5.4 | 30.5 | left_hip_roll_link | canon:high_knee_L | 0.028 / 0.043 / 0.135 / 0.794 |
| left_hand_palm_link | 436.0 | 1.0 | 7.2 | 33.9 | left_hip_roll_link | canon:waist_bend_fwd | 0.017 / 0.031 / 0.107 / 0.845 |
| right_shoulder_pitch_link | 252.0 | 0.2 | 0.6 | 3.9 | right_shoulder_roll_link | canon:hands_on_thighs | 0.617 / 0.104 / 0.144 / 0.135 |
| right_shoulder_roll_link | 492.6 | 0.1 | 0.7 | 5.8 | right_shoulder_pitch_link | canon:waist_twist_L | 0.626 / 0.134 / 0.168 / 0.072 |
| right_shoulder_yaw_link | 660.4 | 0.2 | 0.7 | 10.5 | right_shoulder_roll_link | canon:hands_on_thighs | 0.331 / 0.135 / 0.133 / 0.4 |
| right_elbow_link | 266.4 | 0.2 | 0.7 | 13.1 | right_shoulder_yaw_link | canon:bow_squat | 0.353 / 0.098 / 0.172 / 0.378 |
| right_wrist_roll_link | 163.8 | 0.3 | 1.1 | 6.1 | right_elbow_link | canon:elbows_full_flex | 0.651 / 0.049 / 0.103 / 0.197 |
| right_wrist_pitch_link | 204.3 | 1.2 | 3.7 | 28.7 | right_hip_roll_link | canon:high_knee_R | 0.064 / 0.054 / 0.13 / 0.752 |
| right_wrist_yaw_link | 161.2 | 15.0 | 18.1 | 40.0 | right_hip_pitch_link | canon:waist_bend_fwd | 0.0 / 0.0 / 0.029 / 0.971 |
| right_hand_palm_link | 436.0 | 23.0 | 28.8 | 40.0 | right_hip_roll_link | canon:waist_bend_fwd | 0.0 / 0.0 / 0.0 / 1.0 |

## pose set: corpus

| link | area cm² | min mm | p05 mm | median mm | worst vs | worst pose | area frac allowed 0 / 1.59 / 3.18 / 6.35 |
|---|---|---|---|---|---|---|---|
| pelvis | 800.5 | 0.0 | 0.2 | 21.4 | right_hip_pitch_link | corpus:4495 | 0.257 / 0.03 / 0.065 / 0.648 |
| pelvis_contour_link | 787.3 | 2.9 | 9.6 | 35.4 | left_hip_pitch_link | corpus:3003 | 0.019 / 0.032 / 0.058 / 0.892 |
| left_hip_pitch_link | 529.1 | 0.0 | 0.2 | 16.5 | pelvis | corpus:6015 | 0.273 / 0.042 / 0.127 / 0.559 |
| left_hip_roll_link | 777.0 | 0.0 | 0.5 | 18.8 | left_hip_pitch_link | corpus:42 | 0.287 / 0.035 / 0.123 / 0.555 |
| left_hip_yaw_link | 1363.2 | 0.0 | 0.7 | 16.8 | left_knee_link | corpus:1745 | 0.269 / 0.068 / 0.201 / 0.463 |
| left_knee_link | 1753.4 | 0.0 | 1.2 | 40.0 | left_hip_yaw_link | corpus:4089 | 0.113 / 0.021 / 0.055 / 0.81 |
| left_ankle_pitch_link | 39.5 | 0.1 | 0.7 | 4.0 | left_ankle_roll_link | corpus:4202 | 0.792 / 0.208 / 0.0 / 0.0 |
| left_ankle_roll_link | 912.2 | 0.1 | 1.5 | 19.4 | left_knee_link | corpus:3322 | 0.208 / 0.06 / 0.106 / 0.626 |
| right_hip_pitch_link | 529.1 | 0.0 | 0.2 | 15.6 | pelvis | corpus:2638 | 0.258 / 0.038 / 0.164 / 0.541 |
| right_hip_roll_link | 777.0 | 0.0 | 0.6 | 18.2 | right_hip_yaw_link | corpus:4712 | 0.289 / 0.04 / 0.137 / 0.534 |
| right_hip_yaw_link | 1363.2 | 0.0 | 0.7 | 17.1 | right_knee_link | corpus:1305 | 0.254 / 0.07 / 0.203 / 0.473 |
| right_knee_link | 1753.4 | 0.1 | 1.2 | 40.0 | right_hip_yaw_link | corpus:1102 | 0.113 / 0.023 / 0.06 / 0.804 |
| right_ankle_pitch_link | 39.5 | 0.2 | 0.8 | 4.0 | right_ankle_roll_link | corpus:4448 | 0.823 / 0.177 / 0.0 / 0.0 |
| right_ankle_roll_link | 912.2 | 0.1 | 1.8 | 17.4 | right_knee_link | corpus:4950 | 0.251 / 0.089 / 0.129 / 0.531 |
| waist_yaw_link | 513.2 | 0.0 | 0.8 | 8.0 | pelvis | corpus:4202 | 0.474 / 0.136 / 0.349 / 0.04 |
| waist_roll_link | 30.8 | 1.0 | 1.1 | 2.5 | waist_yaw_link | corpus:3750 | 0.816 / 0.184 / 0.0 / 0.0 |
| torso_link | 7528.8 | 0.1 | 2.6 | 24.6 | left_shoulder_roll_link | corpus:2796 | 0.109 / 0.057 / 0.127 / 0.707 |
| head_link | 987.9 | 8.3 | 28.2 | 40.0 | right_shoulder_roll_link | corpus:3664 | 0.0 / 0.0 / 0.006 / 0.994 |
| left_shoulder_pitch_link | 252.0 | 0.0 | 0.0 | 3.2 | left_shoulder_roll_link | corpus:4574 | 0.651 / 0.277 / 0.04 / 0.032 |
| left_shoulder_roll_link | 492.6 | 0.0 | 0.0 | 4.7 | left_shoulder_pitch_link | corpus:1211 | 0.679 / 0.138 / 0.13 / 0.053 |
| left_shoulder_yaw_link | 660.4 | 0.0 | 0.1 | 6.0 | left_shoulder_roll_link | corpus:3707 | 0.482 / 0.218 / 0.206 / 0.094 |
| left_elbow_link | 266.4 | 0.0 | 0.1 | 12.0 | left_shoulder_yaw_link | corpus:5479 | 0.37 / 0.108 / 0.21 / 0.312 |
| left_wrist_roll_link | 163.8 | 0.0 | 0.2 | 4.0 | left_elbow_link | corpus:5979 | 0.7 / 0.068 / 0.126 / 0.106 |
| left_wrist_pitch_link | 204.3 | 0.3 | 0.8 | 5.8 | left_hip_pitch_link | corpus:5710 | 0.502 / 0.182 / 0.181 / 0.135 |
| left_wrist_yaw_link | 161.2 | 0.1 | 0.9 | 5.7 | left_hip_roll_link | corpus:4651 | 0.515 / 0.093 / 0.16 / 0.231 |
| left_hand_palm_link | 436.0 | 0.4 | 3.0 | 18.6 | left_hip_pitch_link | corpus:1223 | 0.074 / 0.098 / 0.144 / 0.684 |
| right_shoulder_pitch_link | 252.0 | 0.0 | 0.0 | 3.2 | right_shoulder_roll_link | corpus:4087 | 0.631 / 0.284 / 0.044 / 0.041 |
| right_shoulder_roll_link | 492.6 | 0.0 | 0.0 | 4.4 | right_shoulder_pitch_link | corpus:4240 | 0.683 / 0.147 / 0.118 / 0.052 |
| right_shoulder_yaw_link | 660.4 | 0.0 | 0.1 | 6.8 | right_shoulder_roll_link | corpus:4786 | 0.463 / 0.218 / 0.198 / 0.121 |
| right_elbow_link | 266.4 | 0.0 | 0.1 | 9.3 | right_shoulder_yaw_link | corpus:211 | 0.425 / 0.143 / 0.216 / 0.215 |
| right_wrist_roll_link | 163.8 | 0.0 | 0.2 | 3.1 | right_elbow_link | corpus:5248 | 0.794 / 0.18 / 0.025 / 0.0 |
| right_wrist_pitch_link | 204.3 | 0.3 | 0.9 | 5.3 | right_hip_roll_link | corpus:1342 | 0.579 / 0.242 / 0.17 / 0.009 |
| right_wrist_yaw_link | 161.2 | 0.3 | 1.3 | 8.8 | right_hip_roll_link | corpus:5807 | 0.35 / 0.124 / 0.183 / 0.342 |
| right_hand_palm_link | 436.0 | 0.2 | 2.2 | 17.6 | right_hip_roll_link | corpus:4923 | 0.12 / 0.041 / 0.148 / 0.691 |

## pose set: grid

| link | area cm² | min mm | p05 mm | median mm | worst vs | worst pose | area frac allowed 0 / 1.59 / 3.18 / 6.35 |
|---|---|---|---|---|---|---|---|
| pelvis | 800.5 | 0.0 | 0.5 | 8.7 | right_hip_pitch_link | grid:left_hip_pitch_joint=41,right_hip_pitch_joint=-83 | 0.396 / 0.085 / 0.14 / 0.379 |
| pelvis_contour_link | 787.3 | 0.2 | 1.7 | 14.2 | right_hip_roll_link | grid:right_hip_pitch_joint=-83,right_hip_roll_joint=30 | 0.302 / 0.076 / 0.125 / 0.497 |
| left_hip_pitch_link | 529.1 | 0.1 | 0.6 | 10.4 | left_hip_roll_link | grid:left_hip_pitch_joint=103,left_hip_roll_joint=90 | 0.341 / 0.086 / 0.294 / 0.279 |
| left_hip_roll_link | 777.0 | 0.0 | 0.7 | 9.6 | left_hip_pitch_link | grid:left_hip_pitch_joint=-145,left_hip_roll_joint=130 | 0.41 / 0.097 / 0.223 / 0.269 |
| left_hip_yaw_link | 1363.2 | 0.1 | 0.9 | 6.7 | left_hip_roll_link | grid:left_hip_pitch_joint=-21,left_hip_roll_joint=-30 | 0.495 / 0.109 / 0.239 / 0.157 |
| left_knee_link | 1753.4 | 0.1 | 1.4 | 19.1 | left_hip_yaw_link | grid:left_hip_yaw_joint=158,left_knee_joint=46 | 0.169 / 0.062 / 0.151 / 0.618 |
| left_ankle_pitch_link | 39.5 | 0.2 | 1.0 | 4.0 | left_knee_link | grid:left_knee_joint=-5,left_ankle_pitch_joint=-26 | 0.803 / 0.142 / 0.054 / 0.0 |
| left_ankle_roll_link | 912.2 | 0.3 | 1.4 | 8.7 | left_knee_link | grid:left_knee_joint=29,left_ankle_pitch_joint=-50 | 0.313 / 0.158 / 0.314 / 0.215 |
| right_hip_pitch_link | 529.1 | 0.1 | 0.5 | 10.9 | right_hip_roll_link | grid:right_hip_pitch_joint=103,right_hip_roll_joint=-90 | 0.313 / 0.079 / 0.277 / 0.33 |
| right_hip_roll_link | 777.0 | 0.1 | 0.7 | 8.4 | right_hip_yaw_link | grid:right_hip_roll_joint=-30,right_hip_yaw_joint=32 | 0.44 / 0.112 / 0.206 / 0.242 |
| right_hip_yaw_link | 1363.2 | 0.1 | 0.9 | 8.7 | right_knee_link | grid:right_hip_pitch_joint=72,right_knee_joint=-5 | 0.401 / 0.118 / 0.298 / 0.183 |
| right_knee_link | 1753.4 | 0.1 | 1.3 | 17.6 | right_hip_yaw_link | grid:right_hip_yaw_joint=-158,right_knee_joint=165 | 0.174 / 0.066 / 0.168 / 0.592 |
| right_ankle_pitch_link | 39.5 | 0.3 | 1.2 | 4.2 | right_ankle_roll_link | grid:right_hip_pitch_joint=72,right_hip_roll_joint=-170 | 0.771 / 0.229 / 0.0 / 0.0 |
| right_ankle_roll_link | 912.2 | 0.4 | 1.5 | 9.5 | right_knee_link | grid:right_hip_pitch_joint=134,right_ankle_pitch_joint=6 | 0.285 / 0.134 / 0.278 / 0.304 |
| waist_yaw_link | 513.2 | 0.2 | 0.9 | 8.1 | pelvis | grid:waist_yaw_joint=150,waist_roll_joint=-30 | 0.46 / 0.15 / 0.353 / 0.037 |
| waist_roll_link | 30.8 | 0.9 | 1.1 | 2.5 | waist_yaw_link | grid:waist_yaw_joint=-60,waist_roll_joint=-24 | 0.816 / 0.184 / 0.0 / 0.0 |
| torso_link | 7528.8 | 0.3 | 3.7 | 26.7 | left_hip_yaw_link | grid:left_hip_pitch_joint=165,left_hip_roll_joint=-10 | 0.073 / 0.05 / 0.126 / 0.751 |
| head_link | 987.9 | 1.2 | 9.8 | 33.3 | right_elbow_link | grid:right_shoulder_pitch_joint=-144,right_elbow_joint=30 | 0.013 / 0.027 / 0.08 / 0.879 |
| left_shoulder_pitch_link | 252.0 | 0.1 | 0.3 | 3.6 | left_shoulder_roll_link | grid:left_shoulder_pitch_joint=153,left_shoulder_roll_joint=-3 | 0.65 / 0.28 / 0.043 / 0.026 |
| left_shoulder_roll_link | 492.6 | 0.1 | 0.2 | 3.8 | left_shoulder_yaw_link | grid:left_shoulder_roll_joint=19,left_shoulder_yaw_joint=120 | 0.73 / 0.112 / 0.106 / 0.051 |
| left_shoulder_yaw_link | 660.4 | 0.1 | 0.3 | 7.1 | left_shoulder_roll_link | grid:left_shoulder_roll_joint=63,left_shoulder_yaw_joint=-120 | 0.498 / 0.211 / 0.196 / 0.096 |
| left_elbow_link | 266.4 | 0.0 | 0.5 | 8.1 | left_shoulder_yaw_link | grid:left_shoulder_pitch_joint=-144,left_elbow_joint=48 | 0.506 / 0.109 / 0.155 / 0.23 |
| left_wrist_roll_link | 163.8 | 0.1 | 0.5 | 2.6 | left_elbow_link | grid:left_elbow_joint=-42,left_wrist_roll_joint=113 | 0.782 / 0.105 / 0.086 / 0.027 |
| left_wrist_pitch_link | 204.3 | 0.3 | 0.8 | 7.0 | left_hip_roll_link | grid:waist_pitch_joint=0,left_hip_pitch_joint=-114 | 0.501 / 0.185 / 0.215 / 0.099 |
| left_wrist_yaw_link | 161.2 | 0.4 | 0.8 | 4.2 | left_hip_roll_link | grid:waist_roll_joint=-12,left_hip_roll_joint=50 | 0.584 / 0.175 / 0.164 / 0.077 |
| left_hand_palm_link | 436.0 | 0.2 | 0.9 | 4.8 | left_hip_roll_link | grid:waist_pitch_joint=12,left_hip_pitch_joint=-52 | 0.515 / 0.137 / 0.218 / 0.129 |
| right_shoulder_pitch_link | 252.0 | 0.0 | 0.3 | 3.4 | right_shoulder_roll_link | grid:right_shoulder_pitch_joint=153,right_shoulder_roll_joint=-129 | 0.633 / 0.269 / 0.073 / 0.025 |
| right_shoulder_roll_link | 492.6 | 0.0 | 0.2 | 3.9 | right_shoulder_pitch_link | grid:right_shoulder_pitch_joint=87,right_shoulder_roll_joint=-63 | 0.734 / 0.12 / 0.098 / 0.048 |
| right_shoulder_yaw_link | 660.4 | 0.0 | 0.3 | 7.2 | right_shoulder_roll_link | grid:right_shoulder_yaw_joint=60,right_elbow_joint=-6 | 0.48 / 0.183 / 0.214 / 0.123 |
| right_elbow_link | 266.4 | 0.1 | 0.4 | 9.0 | right_shoulder_yaw_link | grid:right_shoulder_roll_joint=-129,right_elbow_joint=-6 | 0.49 / 0.084 / 0.177 / 0.249 |
| right_wrist_roll_link | 163.8 | 0.2 | 0.3 | 2.6 | right_elbow_link | grid:right_elbow_joint=30,right_wrist_roll_joint=-45 | 0.738 / 0.143 / 0.109 / 0.01 |
| right_wrist_pitch_link | 204.3 | 0.1 | 1.0 | 6.1 | right_hip_roll_link | grid:right_shoulder_pitch_joint=21,right_hip_pitch_joint=165 | 0.591 / 0.178 / 0.155 / 0.076 |
| right_wrist_yaw_link | 161.2 | 0.5 | 1.1 | 3.9 | right_hip_roll_link | grid:right_shoulder_roll_joint=3,right_shoulder_yaw_joint=-30 | 0.532 / 0.111 / 0.222 / 0.134 |
| right_hand_palm_link | 436.0 | 0.2 | 1.0 | 4.7 | right_hip_roll_link | grid:waist_roll_joint=6,waist_pitch_joint=18 | 0.545 / 0.155 / 0.193 / 0.107 |

## pose set: sweep

| link | area cm² | min mm | p05 mm | median mm | worst vs | worst pose | area frac allowed 0 / 1.59 / 3.18 / 6.35 |
|---|---|---|---|---|---|---|---|
| pelvis | 800.5 | 0.0 | 0.4 | 19.1 | right_hip_pitch_link | sweep:right_hip_pitch_joint=-83 | 0.256 / 0.029 / 0.102 / 0.613 |
| pelvis_contour_link | 787.3 | 1.7 | 4.8 | 34.9 | left_hip_roll_link | sweep:left_hip_pitch_joint=-114 | 0.092 / 0.032 / 0.077 / 0.799 |
| left_hip_pitch_link | 529.1 | 0.1 | 0.4 | 14.6 | left_hip_roll_link | sweep:left_hip_roll_joint=90 | 0.28 / 0.042 / 0.155 / 0.524 |
| left_hip_roll_link | 777.0 | 0.0 | 0.7 | 17.1 | left_hip_yaw_link | sweep:left_hip_yaw_joint=-16 | 0.311 / 0.043 / 0.135 / 0.511 |
| left_hip_yaw_link | 1363.2 | 0.1 | 0.8 | 14.1 | left_hip_roll_link | sweep:left_hip_pitch_joint=-36 | 0.279 / 0.068 / 0.224 / 0.429 |
| left_knee_link | 1753.4 | 0.1 | 1.3 | 36.5 | left_hip_yaw_link | sweep:left_knee_joint=46 | 0.119 / 0.018 / 0.062 / 0.801 |
| left_ankle_pitch_link | 39.5 | 0.1 | 0.7 | 4.0 | left_ankle_roll_link | sweep:left_ankle_roll_joint=-15 | 0.807 / 0.193 / 0.0 / 0.0 |
| left_ankle_roll_link | 912.2 | 0.3 | 5.0 | 26.9 | left_knee_link | sweep:left_ankle_pitch_joint=-50 | 0.036 / 0.041 / 0.089 / 0.835 |
| right_hip_pitch_link | 529.1 | 0.1 | 0.5 | 15.0 | right_hip_roll_link | sweep:right_hip_roll_joint=-0 | 0.27 / 0.041 / 0.146 / 0.543 |
| right_hip_roll_link | 777.0 | 0.1 | 0.8 | 14.5 | right_hip_yaw_link | sweep:right_hip_yaw_joint=47 | 0.34 / 0.062 / 0.136 / 0.463 |
| right_hip_yaw_link | 1363.2 | 0.1 | 0.8 | 13.5 | right_hip_roll_link | sweep:right_hip_yaw_joint=-142 | 0.297 / 0.083 / 0.257 / 0.363 |
| right_knee_link | 1753.4 | 0.3 | 1.3 | 36.9 | right_hip_yaw_link | sweep:right_knee_joint=-5 | 0.116 / 0.021 / 0.061 / 0.803 |
| right_ankle_pitch_link | 39.5 | 0.2 | 0.8 | 4.1 | right_ankle_roll_link | sweep:right_ankle_roll_joint=-14 | 0.788 / 0.212 / 0.0 / 0.0 |
| right_ankle_roll_link | 912.2 | 0.2 | 5.0 | 25.0 | right_knee_link | sweep:right_ankle_pitch_joint=-46 | 0.035 / 0.044 / 0.094 / 0.827 |
| waist_yaw_link | 513.2 | 0.2 | 0.8 | 8.9 | pelvis | sweep:waist_yaw_joint=105 | 0.451 / 0.131 / 0.346 / 0.072 |
| waist_roll_link | 30.8 | 1.0 | 1.2 | 2.6 | waist_yaw_link | sweep:waist_roll_joint=-6 | 0.8 / 0.2 / 0.0 / 0.0 |
| torso_link | 7528.8 | 1.1 | 9.1 | 40.0 | right_shoulder_pitch_link | sweep:right_shoulder_pitch_joint=-144 | 0.023 / 0.018 / 0.037 / 0.922 |
| head_link | 987.9 | 15.5 | 28.8 | 40.0 | left_shoulder_pitch_link | sweep:left_shoulder_pitch_joint=38 | 0.0 / 0.0 / 0.001 / 0.999 |
| left_shoulder_pitch_link | 252.0 | 0.0 | 0.3 | 3.3 | left_shoulder_roll_link | sweep:left_shoulder_roll_joint=96 | 0.65 / 0.263 / 0.06 / 0.026 |
| left_shoulder_roll_link | 492.6 | 0.0 | 0.2 | 5.3 | left_shoulder_pitch_link | sweep:left_shoulder_roll_joint=118 | 0.64 / 0.13 / 0.156 / 0.074 |
| left_shoulder_yaw_link | 660.4 | 0.1 | 0.3 | 9.1 | left_shoulder_roll_link | sweep:left_shoulder_yaw_joint=-15 | 0.35 / 0.201 / 0.163 / 0.286 |
| left_elbow_link | 266.4 | 0.0 | 0.4 | 11.2 | left_shoulder_yaw_link | sweep:left_elbow_joint=48 | 0.412 / 0.087 / 0.186 / 0.315 |
| left_wrist_roll_link | 163.8 | 0.1 | 0.4 | 3.6 | left_elbow_link | sweep:left_wrist_roll_joint=113 | 0.716 / 0.06 / 0.092 / 0.131 |
| left_wrist_pitch_link | 204.3 | 0.4 | 1.4 | 9.7 | left_hip_roll_link | sweep:left_hip_pitch_joint=-114 | 0.328 / 0.196 / 0.13 / 0.346 |
| left_wrist_yaw_link | 161.2 | 0.6 | 1.6 | 10.1 | left_hip_roll_link | sweep:left_hip_roll_joint=120 | 0.342 / 0.094 / 0.272 / 0.292 |
| left_hand_palm_link | 436.0 | 0.5 | 2.2 | 14.2 | left_hip_yaw_link | sweep:left_hip_pitch_joint=-67 | 0.113 / 0.084 / 0.308 / 0.495 |
| right_shoulder_pitch_link | 252.0 | 0.0 | 0.3 | 3.3 | right_shoulder_roll_link | sweep:right_shoulder_roll_joint=-129 | 0.631 / 0.257 / 0.087 / 0.025 |
| right_shoulder_roll_link | 492.6 | 0.0 | 0.2 | 5.6 | right_shoulder_pitch_link | sweep:right_shoulder_roll_joint=-63 | 0.631 / 0.136 / 0.162 / 0.071 |
| right_shoulder_yaw_link | 660.4 | 0.0 | 0.3 | 8.5 | right_shoulder_roll_link | sweep:right_shoulder_yaw_joint=30 | 0.435 / 0.165 / 0.134 / 0.266 |
| right_elbow_link | 266.4 | 0.1 | 0.3 | 11.1 | right_shoulder_yaw_link | sweep:right_elbow_joint=-51 | 0.434 / 0.084 / 0.15 / 0.332 |
| right_wrist_roll_link | 163.8 | 0.1 | 0.4 | 5.8 | right_elbow_link | sweep:right_wrist_roll_joint=-79 | 0.66 / 0.04 / 0.123 / 0.177 |
| right_wrist_pitch_link | 204.3 | 0.6 | 2.4 | 15.3 | right_hip_roll_link | sweep:right_hip_pitch_joint=-129 | 0.15 / 0.174 / 0.187 / 0.488 |
| right_wrist_yaw_link | 161.2 | 1.4 | 3.1 | 15.5 | right_hip_pitch_link | sweep:right_shoulder_yaw_joint=120 | 0.083 / 0.077 / 0.244 / 0.597 |
| right_hand_palm_link | 436.0 | 0.5 | 2.7 | 15.7 | right_hip_roll_link | sweep:right_hip_roll_joint=-40 | 0.15 / 0.116 / 0.284 / 0.449 |
