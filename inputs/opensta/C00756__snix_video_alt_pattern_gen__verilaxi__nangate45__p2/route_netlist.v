module snix_video_alt_pattern_gen (active_video,
    frame_sel,
    pixel_data,
    pixel_x,
    pixel_y);
 input active_video;
 input frame_sel;
 output [23:0] pixel_data;
 input [9:0] pixel_x;
 input [9:0] pixel_y;

 wire _000_;
 wire _001_;
 wire _002_;
 wire _003_;
 wire _004_;
 wire _005_;
 wire _006_;
 wire _007_;
 wire _008_;
 wire _009_;
 wire _010_;
 wire _011_;
 wire _012_;
 wire _013_;
 wire _014_;
 wire _015_;
 wire _016_;
 wire _017_;
 wire _018_;
 wire _019_;
 wire _020_;
 wire _021_;
 wire _022_;
 wire _023_;
 wire _024_;
 wire _025_;
 wire _026_;
 wire _027_;
 wire _028_;
 wire _029_;
 wire _030_;
 wire _031_;
 wire _032_;
 wire _033_;
 wire _034_;
 wire _035_;
 wire _036_;
 wire _037_;
 wire _038_;
 wire _039_;
 wire _041_;
 wire _042_;
 wire _043_;
 wire _044_;
 wire _045_;
 wire _046_;
 wire _047_;
 wire _048_;
 wire _049_;
 wire _050_;
 wire _051_;
 wire _052_;
 wire _053_;
 wire _054_;
 wire _055_;
 wire _056_;
 wire _057_;
 wire _058_;
 wire _059_;
 wire _060_;
 wire _061_;
 wire _062_;
 wire _063_;
 wire _064_;
 wire _065_;
 wire _066_;
 wire _067_;
 wire _068_;
 wire _069_;
 wire _070_;
 wire _071_;
 wire _072_;
 wire _073_;
 wire _074_;
 wire _075_;
 wire _076_;
 wire _077_;
 wire _078_;
 wire _079_;
 wire _080_;
 wire _081_;
 wire _082_;
 wire _083_;
 wire _084_;
 wire _085_;
 wire _086_;
 wire _087_;
 wire _088_;
 wire _089_;
 wire _090_;
 wire _091_;
 wire _092_;
 wire _093_;
 wire _094_;
 wire _095_;
 wire _096_;
 wire _097_;
 wire _098_;
 wire \box_x0[6] ;
 wire net1;
 wire net10;
 wire net11;
 wire net12;
 wire net13;
 wire net14;
 wire net15;
 wire net16;
 wire net17;
 wire net18;
 wire net2;
 wire net26;
 wire net27;
 wire net28;
 wire net29;
 wire net3;
 wire net30;
 wire net4;
 wire net5;
 wire net6;
 wire net7;
 wire net8;
 wire net9;

 FILLCELL_X32 FILLER_0_1 ();
 FILLCELL_X32 FILLER_0_129 ();
 FILLCELL_X4 FILLER_0_161 ();
 FILLCELL_X1 FILLER_0_165 ();
 FILLCELL_X32 FILLER_0_33 ();
 FILLCELL_X32 FILLER_0_65 ();
 FILLCELL_X32 FILLER_0_97 ();
 FILLCELL_X8 FILLER_10_1 ();
 FILLCELL_X32 FILLER_10_115 ();
 FILLCELL_X16 FILLER_10_147 ();
 FILLCELL_X2 FILLER_10_163 ();
 FILLCELL_X1 FILLER_10_165 ();
 FILLCELL_X32 FILLER_10_19 ();
 FILLCELL_X32 FILLER_10_51 ();
 FILLCELL_X32 FILLER_10_83 ();
 FILLCELL_X1 FILLER_10_9 ();
 FILLCELL_X8 FILLER_11_1 ();
 FILLCELL_X32 FILLER_11_127 ();
 FILLCELL_X4 FILLER_11_159 ();
 FILLCELL_X32 FILLER_11_16 ();
 FILLCELL_X2 FILLER_11_163 ();
 FILLCELL_X1 FILLER_11_165 ();
 FILLCELL_X8 FILLER_11_48 ();
 FILLCELL_X4 FILLER_11_56 ();
 FILLCELL_X16 FILLER_11_70 ();
 FILLCELL_X4 FILLER_11_9 ();
 FILLCELL_X32 FILLER_11_95 ();
 FILLCELL_X1 FILLER_12_1 ();
 FILLCELL_X2 FILLER_12_100 ();
 FILLCELL_X32 FILLER_12_105 ();
 FILLCELL_X32 FILLER_12_13 ();
 FILLCELL_X16 FILLER_12_137 ();
 FILLCELL_X8 FILLER_12_153 ();
 FILLCELL_X4 FILLER_12_161 ();
 FILLCELL_X1 FILLER_12_165 ();
 FILLCELL_X16 FILLER_12_45 ();
 FILLCELL_X4 FILLER_12_5 ();
 FILLCELL_X4 FILLER_12_61 ();
 FILLCELL_X1 FILLER_12_75 ();
 FILLCELL_X1 FILLER_12_85 ();
 FILLCELL_X1 FILLER_12_9 ();
 FILLCELL_X2 FILLER_12_90 ();
 FILLCELL_X1 FILLER_13_1 ();
 FILLCELL_X16 FILLER_13_11 ();
 FILLCELL_X32 FILLER_13_120 ();
 FILLCELL_X8 FILLER_13_152 ();
 FILLCELL_X2 FILLER_13_27 ();
 FILLCELL_X2 FILLER_13_39 ();
 FILLCELL_X1 FILLER_13_41 ();
 FILLCELL_X16 FILLER_13_44 ();
 FILLCELL_X4 FILLER_13_60 ();
 FILLCELL_X2 FILLER_13_64 ();
 FILLCELL_X8 FILLER_13_77 ();
 FILLCELL_X2 FILLER_13_85 ();
 FILLCELL_X2 FILLER_13_92 ();
 FILLCELL_X8 FILLER_14_1 ();
 FILLCELL_X2 FILLER_14_103 ();
 FILLCELL_X4 FILLER_14_108 ();
 FILLCELL_X2 FILLER_14_112 ();
 FILLCELL_X32 FILLER_14_116 ();
 FILLCELL_X2 FILLER_14_13 ();
 FILLCELL_X8 FILLER_14_148 ();
 FILLCELL_X1 FILLER_14_156 ();
 FILLCELL_X4 FILLER_14_30 ();
 FILLCELL_X4 FILLER_14_36 ();
 FILLCELL_X16 FILLER_14_48 ();
 FILLCELL_X4 FILLER_14_64 ();
 FILLCELL_X2 FILLER_14_68 ();
 FILLCELL_X2 FILLER_14_72 ();
 FILLCELL_X2 FILLER_14_78 ();
 FILLCELL_X4 FILLER_14_83 ();
 FILLCELL_X2 FILLER_14_87 ();
 FILLCELL_X4 FILLER_14_9 ();
 FILLCELL_X1 FILLER_14_92 ();
 FILLCELL_X2 FILLER_15_1 ();
 FILLCELL_X16 FILLER_15_102 ();
 FILLCELL_X2 FILLER_15_118 ();
 FILLCELL_X1 FILLER_15_129 ();
 FILLCELL_X16 FILLER_15_133 ();
 FILLCELL_X8 FILLER_15_149 ();
 FILLCELL_X2 FILLER_15_157 ();
 FILLCELL_X1 FILLER_15_162 ();
 FILLCELL_X2 FILLER_15_23 ();
 FILLCELL_X16 FILLER_15_31 ();
 FILLCELL_X8 FILLER_15_47 ();
 FILLCELL_X4 FILLER_15_55 ();
 FILLCELL_X1 FILLER_15_59 ();
 FILLCELL_X2 FILLER_15_6 ();
 FILLCELL_X1 FILLER_15_66 ();
 FILLCELL_X32 FILLER_15_70 ();
 FILLCELL_X1 FILLER_15_8 ();
 FILLCELL_X16 FILLER_16_1 ();
 FILLCELL_X8 FILLER_16_110 ();
 FILLCELL_X4 FILLER_16_118 ();
 FILLCELL_X1 FILLER_16_122 ();
 FILLCELL_X32 FILLER_16_128 ();
 FILLCELL_X2 FILLER_16_160 ();
 FILLCELL_X1 FILLER_16_162 ();
 FILLCELL_X2 FILLER_16_17 ();
 FILLCELL_X1 FILLER_16_19 ();
 FILLCELL_X32 FILLER_16_30 ();
 FILLCELL_X32 FILLER_16_62 ();
 FILLCELL_X16 FILLER_16_94 ();
 FILLCELL_X32 FILLER_17_1 ();
 FILLCELL_X32 FILLER_17_129 ();
 FILLCELL_X4 FILLER_17_161 ();
 FILLCELL_X1 FILLER_17_165 ();
 FILLCELL_X16 FILLER_17_33 ();
 FILLCELL_X8 FILLER_17_49 ();
 FILLCELL_X4 FILLER_17_57 ();
 FILLCELL_X1 FILLER_17_61 ();
 FILLCELL_X32 FILLER_17_65 ();
 FILLCELL_X32 FILLER_17_97 ();
 FILLCELL_X8 FILLER_18_1 ();
 FILLCELL_X1 FILLER_18_101 ();
 FILLCELL_X32 FILLER_18_110 ();
 FILLCELL_X1 FILLER_18_13 ();
 FILLCELL_X16 FILLER_18_142 ();
 FILLCELL_X8 FILLER_18_158 ();
 FILLCELL_X8 FILLER_18_27 ();
 FILLCELL_X1 FILLER_18_35 ();
 FILLCELL_X4 FILLER_18_40 ();
 FILLCELL_X4 FILLER_18_51 ();
 FILLCELL_X16 FILLER_18_59 ();
 FILLCELL_X8 FILLER_18_75 ();
 FILLCELL_X2 FILLER_18_83 ();
 FILLCELL_X4 FILLER_18_9 ();
 FILLCELL_X2 FILLER_18_94 ();
 FILLCELL_X2 FILLER_18_99 ();
 FILLCELL_X4 FILLER_19_1 ();
 FILLCELL_X2 FILLER_19_100 ();
 FILLCELL_X1 FILLER_19_102 ();
 FILLCELL_X32 FILLER_19_106 ();
 FILLCELL_X16 FILLER_19_138 ();
 FILLCELL_X8 FILLER_19_154 ();
 FILLCELL_X4 FILLER_19_162 ();
 FILLCELL_X2 FILLER_19_20 ();
 FILLCELL_X16 FILLER_19_26 ();
 FILLCELL_X1 FILLER_19_42 ();
 FILLCELL_X4 FILLER_19_46 ();
 FILLCELL_X2 FILLER_19_5 ();
 FILLCELL_X32 FILLER_19_64 ();
 FILLCELL_X4 FILLER_19_96 ();
 FILLCELL_X32 FILLER_1_1 ();
 FILLCELL_X32 FILLER_1_129 ();
 FILLCELL_X4 FILLER_1_161 ();
 FILLCELL_X1 FILLER_1_165 ();
 FILLCELL_X32 FILLER_1_33 ();
 FILLCELL_X32 FILLER_1_65 ();
 FILLCELL_X32 FILLER_1_97 ();
 FILLCELL_X16 FILLER_20_1 ();
 FILLCELL_X2 FILLER_20_103 ();
 FILLCELL_X32 FILLER_20_129 ();
 FILLCELL_X4 FILLER_20_161 ();
 FILLCELL_X1 FILLER_20_165 ();
 FILLCELL_X2 FILLER_20_17 ();
 FILLCELL_X1 FILLER_20_19 ();
 FILLCELL_X16 FILLER_20_22 ();
 FILLCELL_X8 FILLER_20_38 ();
 FILLCELL_X4 FILLER_20_46 ();
 FILLCELL_X2 FILLER_20_50 ();
 FILLCELL_X1 FILLER_20_52 ();
 FILLCELL_X2 FILLER_20_62 ();
 FILLCELL_X4 FILLER_20_66 ();
 FILLCELL_X1 FILLER_20_70 ();
 FILLCELL_X8 FILLER_20_95 ();
 FILLCELL_X32 FILLER_21_1 ();
 FILLCELL_X32 FILLER_21_128 ();
 FILLCELL_X4 FILLER_21_160 ();
 FILLCELL_X2 FILLER_21_164 ();
 FILLCELL_X8 FILLER_21_33 ();
 FILLCELL_X4 FILLER_21_41 ();
 FILLCELL_X1 FILLER_21_45 ();
 FILLCELL_X2 FILLER_21_49 ();
 FILLCELL_X1 FILLER_21_51 ();
 FILLCELL_X32 FILLER_21_64 ();
 FILLCELL_X32 FILLER_21_96 ();
 FILLCELL_X32 FILLER_2_1 ();
 FILLCELL_X32 FILLER_2_129 ();
 FILLCELL_X4 FILLER_2_161 ();
 FILLCELL_X1 FILLER_2_165 ();
 FILLCELL_X32 FILLER_2_33 ();
 FILLCELL_X32 FILLER_2_65 ();
 FILLCELL_X32 FILLER_2_97 ();
 FILLCELL_X32 FILLER_3_1 ();
 FILLCELL_X32 FILLER_3_129 ();
 FILLCELL_X4 FILLER_3_161 ();
 FILLCELL_X1 FILLER_3_165 ();
 FILLCELL_X32 FILLER_3_33 ();
 FILLCELL_X32 FILLER_3_65 ();
 FILLCELL_X32 FILLER_3_97 ();
 FILLCELL_X32 FILLER_4_1 ();
 FILLCELL_X32 FILLER_4_129 ();
 FILLCELL_X4 FILLER_4_161 ();
 FILLCELL_X1 FILLER_4_165 ();
 FILLCELL_X32 FILLER_4_33 ();
 FILLCELL_X32 FILLER_4_65 ();
 FILLCELL_X32 FILLER_4_97 ();
 FILLCELL_X32 FILLER_5_1 ();
 FILLCELL_X32 FILLER_5_129 ();
 FILLCELL_X4 FILLER_5_161 ();
 FILLCELL_X1 FILLER_5_165 ();
 FILLCELL_X32 FILLER_5_33 ();
 FILLCELL_X32 FILLER_5_65 ();
 FILLCELL_X32 FILLER_5_97 ();
 FILLCELL_X32 FILLER_6_1 ();
 FILLCELL_X32 FILLER_6_129 ();
 FILLCELL_X4 FILLER_6_161 ();
 FILLCELL_X1 FILLER_6_165 ();
 FILLCELL_X32 FILLER_6_33 ();
 FILLCELL_X32 FILLER_6_65 ();
 FILLCELL_X32 FILLER_6_97 ();
 FILLCELL_X8 FILLER_7_1 ();
 FILLCELL_X32 FILLER_7_120 ();
 FILLCELL_X1 FILLER_7_13 ();
 FILLCELL_X8 FILLER_7_152 ();
 FILLCELL_X4 FILLER_7_160 ();
 FILLCELL_X2 FILLER_7_164 ();
 FILLCELL_X8 FILLER_7_26 ();
 FILLCELL_X4 FILLER_7_34 ();
 FILLCELL_X1 FILLER_7_38 ();
 FILLCELL_X1 FILLER_7_42 ();
 FILLCELL_X4 FILLER_7_47 ();
 FILLCELL_X2 FILLER_7_51 ();
 FILLCELL_X8 FILLER_7_58 ();
 FILLCELL_X8 FILLER_7_75 ();
 FILLCELL_X2 FILLER_7_83 ();
 FILLCELL_X32 FILLER_7_88 ();
 FILLCELL_X4 FILLER_7_9 ();
 FILLCELL_X4 FILLER_8_1 ();
 FILLCELL_X32 FILLER_8_129 ();
 FILLCELL_X4 FILLER_8_161 ();
 FILLCELL_X1 FILLER_8_165 ();
 FILLCELL_X1 FILLER_8_5 ();
 FILLCELL_X4 FILLER_8_66 ();
 FILLCELL_X2 FILLER_8_70 ();
 FILLCELL_X2 FILLER_8_77 ();
 FILLCELL_X1 FILLER_8_79 ();
 FILLCELL_X32 FILLER_8_97 ();
 FILLCELL_X8 FILLER_9_1 ();
 FILLCELL_X32 FILLER_9_128 ();
 FILLCELL_X2 FILLER_9_13 ();
 FILLCELL_X4 FILLER_9_160 ();
 FILLCELL_X2 FILLER_9_164 ();
 FILLCELL_X16 FILLER_9_18 ();
 FILLCELL_X4 FILLER_9_34 ();
 FILLCELL_X2 FILLER_9_38 ();
 FILLCELL_X8 FILLER_9_42 ();
 FILLCELL_X4 FILLER_9_50 ();
 FILLCELL_X1 FILLER_9_56 ();
 FILLCELL_X4 FILLER_9_64 ();
 FILLCELL_X1 FILLER_9_68 ();
 FILLCELL_X8 FILLER_9_74 ();
 FILLCELL_X4 FILLER_9_9 ();
 FILLCELL_X32 FILLER_9_96 ();
 TAPCELL_X1 PHY_EDGE_ROW_0_Left_22 ();
 TAPCELL_X1 PHY_EDGE_ROW_0_Right_0 ();
 TAPCELL_X1 PHY_EDGE_ROW_10_Left_32 ();
 TAPCELL_X1 PHY_EDGE_ROW_10_Right_10 ();
 TAPCELL_X1 PHY_EDGE_ROW_11_Left_33 ();
 TAPCELL_X1 PHY_EDGE_ROW_11_Right_11 ();
 TAPCELL_X1 PHY_EDGE_ROW_12_Left_34 ();
 TAPCELL_X1 PHY_EDGE_ROW_12_Right_12 ();
 TAPCELL_X1 PHY_EDGE_ROW_13_Left_35 ();
 TAPCELL_X1 PHY_EDGE_ROW_13_Right_13 ();
 TAPCELL_X1 PHY_EDGE_ROW_14_Left_36 ();
 TAPCELL_X1 PHY_EDGE_ROW_14_Right_14 ();
 TAPCELL_X1 PHY_EDGE_ROW_15_Left_37 ();
 TAPCELL_X1 PHY_EDGE_ROW_15_Right_15 ();
 TAPCELL_X1 PHY_EDGE_ROW_16_Left_38 ();
 TAPCELL_X1 PHY_EDGE_ROW_16_Right_16 ();
 TAPCELL_X1 PHY_EDGE_ROW_17_Left_39 ();
 TAPCELL_X1 PHY_EDGE_ROW_17_Right_17 ();
 TAPCELL_X1 PHY_EDGE_ROW_18_Left_40 ();
 TAPCELL_X1 PHY_EDGE_ROW_18_Right_18 ();
 TAPCELL_X1 PHY_EDGE_ROW_19_Left_41 ();
 TAPCELL_X1 PHY_EDGE_ROW_19_Right_19 ();
 TAPCELL_X1 PHY_EDGE_ROW_1_Left_23 ();
 TAPCELL_X1 PHY_EDGE_ROW_1_Right_1 ();
 TAPCELL_X1 PHY_EDGE_ROW_20_Left_42 ();
 TAPCELL_X1 PHY_EDGE_ROW_20_Right_20 ();
 TAPCELL_X1 PHY_EDGE_ROW_21_Left_43 ();
 TAPCELL_X1 PHY_EDGE_ROW_21_Right_21 ();
 TAPCELL_X1 PHY_EDGE_ROW_2_Left_24 ();
 TAPCELL_X1 PHY_EDGE_ROW_2_Right_2 ();
 TAPCELL_X1 PHY_EDGE_ROW_3_Left_25 ();
 TAPCELL_X1 PHY_EDGE_ROW_3_Right_3 ();
 TAPCELL_X1 PHY_EDGE_ROW_4_Left_26 ();
 TAPCELL_X1 PHY_EDGE_ROW_4_Right_4 ();
 TAPCELL_X1 PHY_EDGE_ROW_5_Left_27 ();
 TAPCELL_X1 PHY_EDGE_ROW_5_Right_5 ();
 TAPCELL_X1 PHY_EDGE_ROW_6_Left_28 ();
 TAPCELL_X1 PHY_EDGE_ROW_6_Right_6 ();
 TAPCELL_X1 PHY_EDGE_ROW_7_Left_29 ();
 TAPCELL_X1 PHY_EDGE_ROW_7_Right_7 ();
 TAPCELL_X1 PHY_EDGE_ROW_8_Left_30 ();
 TAPCELL_X1 PHY_EDGE_ROW_8_Right_8 ();
 TAPCELL_X1 PHY_EDGE_ROW_9_Left_31 ();
 TAPCELL_X1 PHY_EDGE_ROW_9_Right_9 ();
 INV_X1 _099_ (.A(net2),
    .ZN(\box_x0[6] ));
 NOR2_X4 _101_ (.A1(net6),
    .A2(net7),
    .ZN(_041_));
 INV_X1 _102_ (.A(_041_),
    .ZN(_000_));
 NOR2_X1 _103_ (.A1(net8),
    .A2(_003_),
    .ZN(_042_));
 INV_X1 _104_ (.A(_007_),
    .ZN(_043_));
 NOR2_X1 _105_ (.A1(net4),
    .A2(net3),
    .ZN(_044_));
 INV_X1 _106_ (.A(_008_),
    .ZN(_045_));
 OAI21_X1 _107_ (.A(_043_),
    .B1(_044_),
    .B2(_045_),
    .ZN(_046_));
 AOI21_X1 _108_ (.A(_005_),
    .B1(_046_),
    .B2(_006_),
    .ZN(_047_));
 INV_X1 _109_ (.A(_004_),
    .ZN(_048_));
 OAI21_X1 _110_ (.A(_042_),
    .B1(_047_),
    .B2(_048_),
    .ZN(_049_));
 NOR2_X1 _111_ (.A1(net29),
    .A2(_010_),
    .ZN(_050_));
 NAND2_X1 _112_ (.A1(net4),
    .A2(net3),
    .ZN(_051_));
 OAI21_X1 _113_ (.A(_043_),
    .B1(_051_),
    .B2(_045_),
    .ZN(_052_));
 INV_X1 _114_ (.A(_052_),
    .ZN(_053_));
 OAI21_X1 _115_ (.A(_050_),
    .B1(_053_),
    .B2(_009_),
    .ZN(_054_));
 NAND2_X1 _116_ (.A1(_054_),
    .A2(_012_),
    .ZN(_055_));
 NOR2_X1 _117_ (.A1(net14),
    .A2(net13),
    .ZN(_056_));
 NAND2_X1 _118_ (.A1(net12),
    .A2(net11),
    .ZN(_057_));
 NAND2_X1 _119_ (.A1(net10),
    .A2(net9),
    .ZN(_058_));
 OAI21_X1 _120_ (.A(_056_),
    .B1(_057_),
    .B2(_058_),
    .ZN(_059_));
 INV_X1 _121_ (.A(net1),
    .ZN(_060_));
 NOR3_X1 _122_ (.A1(_060_),
    .A2(_011_),
    .A3(net15),
    .ZN(_061_));
 NAND2_X1 _123_ (.A1(_059_),
    .A2(_061_),
    .ZN(_062_));
 INV_X1 _124_ (.A(net13),
    .ZN(_063_));
 NOR2_X1 _125_ (.A1(net10),
    .A2(net9),
    .ZN(_064_));
 OAI21_X1 _126_ (.A(_063_),
    .B1(_064_),
    .B2(_057_),
    .ZN(_065_));
 AOI21_X1 _127_ (.A(_062_),
    .B1(net14),
    .B2(_065_),
    .ZN(_066_));
 NAND3_X1 _128_ (.A1(_049_),
    .A2(_055_),
    .A3(_066_),
    .ZN(_067_));
 INV_X1 _129_ (.A(net30),
    .ZN(_068_));
 NAND3_X2 _130_ (.A1(_068_),
    .A2(net28),
    .A3(net29),
    .ZN(_069_));
 INV_X1 _131_ (.A(net5),
    .ZN(_070_));
 INV_X2 _132_ (.A(net28),
    .ZN(_071_));
 NAND2_X1 _133_ (.A1(_071_),
    .A2(net30),
    .ZN(_072_));
 NAND3_X2 _134_ (.A1(_069_),
    .A2(_070_),
    .A3(_072_),
    .ZN(_073_));
 NAND2_X2 _135_ (.A1(_069_),
    .A2(net29),
    .ZN(_074_));
 INV_X2 _136_ (.A(_074_),
    .ZN(_075_));
 NAND2_X2 _137_ (.A1(_073_),
    .A2(_075_),
    .ZN(_076_));
 NOR3_X4 _138_ (.A1(net27),
    .A2(_001_),
    .A3(_071_),
    .ZN(_077_));
 INV_X2 _139_ (.A(_077_),
    .ZN(_078_));
 OAI21_X4 _140_ (.A(net28),
    .B1(net27),
    .B2(_002_),
    .ZN(_079_));
 NAND3_X2 _141_ (.A1(_076_),
    .A2(_078_),
    .A3(net26),
    .ZN(_080_));
 NOR2_X1 _142_ (.A1(_080_),
    .A2(_060_),
    .ZN(_081_));
 XNOR2_X1 _143_ (.A(_067_),
    .B(_081_),
    .ZN(net18));
 NAND4_X1 _144_ (.A1(_076_),
    .A2(net5),
    .A3(_078_),
    .A4(net26),
    .ZN(_082_));
 INV_X1 _145_ (.A(net4),
    .ZN(_083_));
 NAND3_X1 _146_ (.A1(_071_),
    .A2(net30),
    .A3(net29),
    .ZN(_084_));
 NAND2_X2 _147_ (.A1(_079_),
    .A2(_084_),
    .ZN(_085_));
 OAI21_X2 _148_ (.A(_070_),
    .B1(_085_),
    .B2(_077_),
    .ZN(_086_));
 NAND3_X2 _149_ (.A1(_082_),
    .A2(_083_),
    .A3(_086_),
    .ZN(_087_));
 NAND2_X1 _150_ (.A1(_069_),
    .A2(_072_),
    .ZN(_088_));
 XNOR2_X2 _151_ (.A(_086_),
    .B(_088_),
    .ZN(_089_));
 NAND2_X4 _152_ (.A1(_087_),
    .A2(_089_),
    .ZN(_090_));
 XNOR2_X1 _153_ (.A(_073_),
    .B(_074_),
    .ZN(_091_));
 NAND2_X1 _154_ (.A1(_080_),
    .A2(_091_),
    .ZN(_092_));
 NAND4_X1 _155_ (.A1(_076_),
    .A2(_078_),
    .A3(net26),
    .A4(_075_),
    .ZN(_093_));
 NAND2_X2 _156_ (.A1(_092_),
    .A2(_093_),
    .ZN(_094_));
 NAND3_X2 _157_ (.A1(_076_),
    .A2(_077_),
    .A3(net26),
    .ZN(_095_));
 OAI21_X1 _158_ (.A(_095_),
    .B1(net26),
    .B2(_076_),
    .ZN(_096_));
 NOR2_X4 _159_ (.A1(_094_),
    .A2(_096_),
    .ZN(_013_));
 NAND2_X1 _160_ (.A1(_082_),
    .A2(_086_),
    .ZN(_014_));
 INV_X1 _161_ (.A(_044_),
    .ZN(_015_));
 NAND2_X1 _162_ (.A1(_014_),
    .A2(_015_),
    .ZN(_016_));
 NAND4_X1 _163_ (.A1(_090_),
    .A2(_013_),
    .A3(_078_),
    .A4(_016_),
    .ZN(_017_));
 INV_X2 _164_ (.A(_090_),
    .ZN(_018_));
 INV_X1 _165_ (.A(_014_),
    .ZN(_019_));
 OAI21_X1 _166_ (.A(_018_),
    .B1(_051_),
    .B2(_019_),
    .ZN(_020_));
 NAND2_X1 _167_ (.A1(_017_),
    .A2(_020_),
    .ZN(_021_));
 INV_X1 _168_ (.A(_094_),
    .ZN(_022_));
 NAND2_X1 _169_ (.A1(_090_),
    .A2(_022_),
    .ZN(_023_));
 NAND3_X1 _170_ (.A1(_087_),
    .A2(_089_),
    .A3(_094_),
    .ZN(_024_));
 NAND2_X1 _171_ (.A1(_023_),
    .A2(_024_),
    .ZN(_025_));
 NAND3_X1 _172_ (.A1(_090_),
    .A2(_078_),
    .A3(_013_),
    .ZN(_026_));
 NAND2_X1 _173_ (.A1(_025_),
    .A2(_026_),
    .ZN(_027_));
 NAND3_X2 _174_ (.A1(_021_),
    .A2(_095_),
    .A3(_027_),
    .ZN(_028_));
 NAND3_X1 _175_ (.A1(_090_),
    .A2(_077_),
    .A3(_013_),
    .ZN(_029_));
 NAND2_X1 _176_ (.A1(_095_),
    .A2(_077_),
    .ZN(_030_));
 NAND3_X1 _177_ (.A1(_089_),
    .A2(_019_),
    .A3(_083_),
    .ZN(_031_));
 NAND2_X1 _178_ (.A1(_095_),
    .A2(net1),
    .ZN(_032_));
 INV_X1 _179_ (.A(_032_),
    .ZN(_033_));
 NAND4_X4 _180_ (.A1(_029_),
    .A2(_030_),
    .A3(_031_),
    .A4(_033_),
    .ZN(_034_));
 NOR2_X2 _181_ (.A1(_028_),
    .A2(_034_),
    .ZN(_035_));
 NAND2_X1 _182_ (.A1(_035_),
    .A2(_067_),
    .ZN(_036_));
 INV_X1 _183_ (.A(_067_),
    .ZN(_037_));
 OAI21_X1 _184_ (.A(_037_),
    .B1(_028_),
    .B2(_034_),
    .ZN(_038_));
 NAND2_X1 _185_ (.A1(_036_),
    .A2(_038_),
    .ZN(net16));
 NOR2_X1 _186_ (.A1(_026_),
    .A2(_060_),
    .ZN(_039_));
 XNOR2_X1 _187_ (.A(_039_),
    .B(_067_),
    .ZN(net17));
 HA_X1 _188_ (.A(net8),
    .B(_000_),
    .CO(_001_),
    .S(_002_));
 HA_X1 _189_ (.A(net29),
    .B(\box_x0[6] ),
    .CO(_003_),
    .S(_004_));
 HA_X1 _190_ (.A(net30),
    .B(\box_x0[6] ),
    .CO(_005_),
    .S(_006_));
 HA_X1 _191_ (.A(net5),
    .B(net2),
    .CO(_007_),
    .S(_008_));
 HA_X1 _192_ (.A(net30),
    .B(\box_x0[6] ),
    .CO(_097_),
    .S(_009_));
 HA_X1 _193_ (.A(net30),
    .B(net2),
    .CO(_010_),
    .S(_098_));
 HA_X1 _194_ (.A(net8),
    .B(\box_x0[6] ),
    .CO(_011_),
    .S(_012_));
 BUF_X1 input1 (.A(active_video),
    .Z(net1));
 BUF_X1 input10 (.A(pixel_y[4]),
    .Z(net10));
 BUF_X1 input11 (.A(pixel_y[5]),
    .Z(net11));
 BUF_X1 input12 (.A(pixel_y[6]),
    .Z(net12));
 BUF_X1 input13 (.A(pixel_y[7]),
    .Z(net13));
 BUF_X1 input14 (.A(pixel_y[8]),
    .Z(net14));
 BUF_X1 input15 (.A(pixel_y[9]),
    .Z(net15));
 BUF_X1 input2 (.A(frame_sel),
    .Z(net2));
 BUF_X1 input3 (.A(pixel_x[4]),
    .Z(net3));
 BUF_X1 input4 (.A(pixel_x[5]),
    .Z(net4));
 BUF_X1 input5 (.A(pixel_x[6]),
    .Z(net5));
 BUF_X1 input6 (.A(pixel_x[7]),
    .Z(net6));
 BUF_X1 input7 (.A(pixel_x[8]),
    .Z(net7));
 BUF_X1 input8 (.A(pixel_x[9]),
    .Z(net8));
 BUF_X1 input9 (.A(pixel_y[3]),
    .Z(net9));
 BUF_X1 output16 (.A(net16),
    .Z(pixel_data[0]));
 BUF_X1 output17 (.A(net18),
    .Z(pixel_data[10]));
 BUF_X1 output18 (.A(net18),
    .Z(pixel_data[11]));
 BUF_X1 output19 (.A(net18),
    .Z(pixel_data[12]));
 BUF_X1 output20 (.A(net18),
    .Z(pixel_data[13]));
 BUF_X1 output21 (.A(net18),
    .Z(pixel_data[14]));
 BUF_X1 output22 (.A(net18),
    .Z(pixel_data[15]));
 BUF_X1 output23 (.A(net17),
    .Z(pixel_data[16]));
 BUF_X1 output24 (.A(net17),
    .Z(pixel_data[17]));
 BUF_X1 output25 (.A(net17),
    .Z(pixel_data[18]));
 BUF_X1 output26 (.A(net17),
    .Z(pixel_data[19]));
 BUF_X1 output27 (.A(net16),
    .Z(pixel_data[1]));
 BUF_X1 output28 (.A(net17),
    .Z(pixel_data[20]));
 BUF_X1 output29 (.A(net17),
    .Z(pixel_data[21]));
 BUF_X1 output30 (.A(net17),
    .Z(pixel_data[22]));
 BUF_X1 output31 (.A(net17),
    .Z(pixel_data[23]));
 BUF_X1 output32 (.A(net16),
    .Z(pixel_data[2]));
 BUF_X1 output33 (.A(net16),
    .Z(pixel_data[3]));
 BUF_X1 output34 (.A(net16),
    .Z(pixel_data[4]));
 BUF_X1 output35 (.A(net16),
    .Z(pixel_data[5]));
 BUF_X1 output36 (.A(net16),
    .Z(pixel_data[6]));
 BUF_X1 output37 (.A(net16),
    .Z(pixel_data[7]));
 BUF_X1 output38 (.A(net18),
    .Z(pixel_data[8]));
 BUF_X1 output39 (.A(net18),
    .Z(pixel_data[9]));
 BUF_X2 place47 (.A(_079_),
    .Z(net26));
 BUF_X1 place48 (.A(_041_),
    .Z(net27));
 BUF_X2 place49 (.A(net8),
    .Z(net28));
 BUF_X1 place50 (.A(net7),
    .Z(net29));
 BUF_X1 place51 (.A(net6),
    .Z(net30));
endmodule
