module RCFilter (bitIn,
    bitOut,
    clk,
    en,
    rst);
 input bitIn;
 output bitOut;
 input clk;
 input en;
 input rst;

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
 wire _040_;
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
 wire _069_;
 wire _070_;
 wire _071_;
 wire _074_;
 wire _075_;
 wire _076_;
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
 wire _092_;
 wire _093_;
 wire _094_;
 wire _095_;
 wire _096_;
 wire _097_;
 wire _098_;
 wire _099_;
 wire _100_;
 wire _101_;
 wire _102_;
 wire _103_;
 wire _104_;
 wire _105_;
 wire _106_;
 wire _107_;
 wire _108_;
 wire _109_;
 wire _110_;
 wire _111_;
 wire _112_;
 wire _113_;
 wire _114_;
 wire _115_;
 wire _116_;
 wire _117_;
 wire _118_;
 wire _119_;
 wire _120_;
 wire _121_;
 wire _122_;
 wire _123_;
 wire _124_;
 wire _125_;
 wire _126_;
 wire _127_;
 wire _128_;
 wire _129_;
 wire _130_;
 wire _131_;
 wire clknet_0_clk;
 wire clknet_1_0__leaf_clk;
 wire clknet_1_1__leaf_clk;
 wire \counter[0] ;
 wire \counter[1] ;
 wire \counter[2] ;
 wire \counter[3] ;
 wire \counter[4] ;
 wire \counter[5] ;
 wire \counter[6] ;
 wire \counter[7] ;
 wire net1;
 wire net2;
 wire net25;
 wire net26;
 wire net27;
 wire net28;
 wire net29;
 wire net3;
 wire net30;
 wire net31;
 wire net32;
 wire net33;
 wire net34;
 wire net35;
 wire net36;
 wire net37;
 wire net38;
 wire net39;
 wire net4;
 wire net40;
 wire net41;
 wire net42;
 wire net43;
 wire net44;
 wire net45;
 wire net46;
 wire net47;
 wire net48;
 wire net49;
 wire net50;
 wire net51;
 wire net52;
 wire net55;
 wire net58;
 wire net59;
 wire net60;
 wire net68;
 wire net69;
 wire net81;

 FILLCELL_X32 FILLER_0_1 ();
 FILLCELL_X32 FILLER_0_129 ();
 FILLCELL_X4 FILLER_0_161 ();
 FILLCELL_X1 FILLER_0_165 ();
 FILLCELL_X32 FILLER_0_33 ();
 FILLCELL_X32 FILLER_0_65 ();
 FILLCELL_X32 FILLER_0_97 ();
 FILLCELL_X32 FILLER_10_1 ();
 FILLCELL_X16 FILLER_10_102 ();
 FILLCELL_X4 FILLER_10_118 ();
 FILLCELL_X2 FILLER_10_122 ();
 FILLCELL_X32 FILLER_10_129 ();
 FILLCELL_X4 FILLER_10_161 ();
 FILLCELL_X1 FILLER_10_165 ();
 FILLCELL_X1 FILLER_10_33 ();
 FILLCELL_X2 FILLER_10_44 ();
 FILLCELL_X1 FILLER_10_46 ();
 FILLCELL_X8 FILLER_10_64 ();
 FILLCELL_X4 FILLER_10_79 ();
 FILLCELL_X1 FILLER_10_83 ();
 FILLCELL_X8 FILLER_10_86 ();
 FILLCELL_X4 FILLER_10_94 ();
 FILLCELL_X1 FILLER_10_98 ();
 FILLCELL_X16 FILLER_11_1 ();
 FILLCELL_X16 FILLER_11_107 ();
 FILLCELL_X1 FILLER_11_123 ();
 FILLCELL_X32 FILLER_11_129 ();
 FILLCELL_X4 FILLER_11_161 ();
 FILLCELL_X1 FILLER_11_165 ();
 FILLCELL_X8 FILLER_11_17 ();
 FILLCELL_X2 FILLER_11_29 ();
 FILLCELL_X1 FILLER_11_31 ();
 FILLCELL_X2 FILLER_11_35 ();
 FILLCELL_X1 FILLER_11_37 ();
 FILLCELL_X4 FILLER_11_41 ();
 FILLCELL_X1 FILLER_11_45 ();
 FILLCELL_X2 FILLER_11_56 ();
 FILLCELL_X1 FILLER_11_58 ();
 FILLCELL_X16 FILLER_11_81 ();
 FILLCELL_X1 FILLER_11_97 ();
 FILLCELL_X8 FILLER_12_1 ();
 FILLCELL_X8 FILLER_12_113 ();
 FILLCELL_X2 FILLER_12_121 ();
 FILLCELL_X2 FILLER_12_13 ();
 FILLCELL_X16 FILLER_12_144 ();
 FILLCELL_X1 FILLER_12_15 ();
 FILLCELL_X4 FILLER_12_160 ();
 FILLCELL_X2 FILLER_12_164 ();
 FILLCELL_X1 FILLER_12_52 ();
 FILLCELL_X1 FILLER_12_61 ();
 FILLCELL_X32 FILLER_12_81 ();
 FILLCELL_X4 FILLER_12_9 ();
 FILLCELL_X8 FILLER_13_1 ();
 FILLCELL_X1 FILLER_13_100 ();
 FILLCELL_X8 FILLER_13_111 ();
 FILLCELL_X4 FILLER_13_119 ();
 FILLCELL_X1 FILLER_13_131 ();
 FILLCELL_X2 FILLER_13_135 ();
 FILLCELL_X1 FILLER_13_137 ();
 FILLCELL_X16 FILLER_13_147 ();
 FILLCELL_X2 FILLER_13_163 ();
 FILLCELL_X1 FILLER_13_165 ();
 FILLCELL_X1 FILLER_13_36 ();
 FILLCELL_X4 FILLER_13_42 ();
 FILLCELL_X1 FILLER_13_46 ();
 FILLCELL_X16 FILLER_13_50 ();
 FILLCELL_X8 FILLER_13_66 ();
 FILLCELL_X1 FILLER_13_74 ();
 FILLCELL_X4 FILLER_13_79 ();
 FILLCELL_X8 FILLER_13_86 ();
 FILLCELL_X4 FILLER_13_9 ();
 FILLCELL_X4 FILLER_13_94 ();
 FILLCELL_X2 FILLER_13_98 ();
 FILLCELL_X32 FILLER_14_1 ();
 FILLCELL_X8 FILLER_14_114 ();
 FILLCELL_X2 FILLER_14_122 ();
 FILLCELL_X1 FILLER_14_124 ();
 FILLCELL_X16 FILLER_14_145 ();
 FILLCELL_X4 FILLER_14_161 ();
 FILLCELL_X1 FILLER_14_165 ();
 FILLCELL_X16 FILLER_14_33 ();
 FILLCELL_X1 FILLER_14_49 ();
 FILLCELL_X16 FILLER_14_65 ();
 FILLCELL_X4 FILLER_14_81 ();
 FILLCELL_X2 FILLER_14_85 ();
 FILLCELL_X32 FILLER_15_1 ();
 FILLCELL_X2 FILLER_15_109 ();
 FILLCELL_X1 FILLER_15_111 ();
 FILLCELL_X2 FILLER_15_115 ();
 FILLCELL_X32 FILLER_15_120 ();
 FILLCELL_X8 FILLER_15_152 ();
 FILLCELL_X4 FILLER_15_160 ();
 FILLCELL_X2 FILLER_15_164 ();
 FILLCELL_X16 FILLER_15_33 ();
 FILLCELL_X2 FILLER_15_49 ();
 FILLCELL_X16 FILLER_15_60 ();
 FILLCELL_X8 FILLER_15_76 ();
 FILLCELL_X4 FILLER_15_84 ();
 FILLCELL_X2 FILLER_15_88 ();
 FILLCELL_X1 FILLER_15_90 ();
 FILLCELL_X16 FILLER_16_1 ();
 FILLCELL_X1 FILLER_16_107 ();
 FILLCELL_X16 FILLER_16_126 ();
 FILLCELL_X1 FILLER_16_142 ();
 FILLCELL_X16 FILLER_16_148 ();
 FILLCELL_X2 FILLER_16_164 ();
 FILLCELL_X32 FILLER_16_20 ();
 FILLCELL_X16 FILLER_16_57 ();
 FILLCELL_X8 FILLER_16_73 ();
 FILLCELL_X4 FILLER_16_81 ();
 FILLCELL_X1 FILLER_16_85 ();
 FILLCELL_X16 FILLER_16_91 ();
 FILLCELL_X32 FILLER_17_1 ();
 FILLCELL_X2 FILLER_17_110 ();
 FILLCELL_X1 FILLER_17_122 ();
 FILLCELL_X2 FILLER_17_157 ();
 FILLCELL_X1 FILLER_17_159 ();
 FILLCELL_X2 FILLER_17_163 ();
 FILLCELL_X1 FILLER_17_165 ();
 FILLCELL_X4 FILLER_17_33 ();
 FILLCELL_X1 FILLER_17_49 ();
 FILLCELL_X4 FILLER_17_53 ();
 FILLCELL_X1 FILLER_17_57 ();
 FILLCELL_X8 FILLER_17_71 ();
 FILLCELL_X2 FILLER_17_79 ();
 FILLCELL_X1 FILLER_17_90 ();
 FILLCELL_X16 FILLER_17_94 ();
 FILLCELL_X32 FILLER_18_1 ();
 FILLCELL_X1 FILLER_18_114 ();
 FILLCELL_X16 FILLER_18_126 ();
 FILLCELL_X1 FILLER_18_142 ();
 FILLCELL_X4 FILLER_18_154 ();
 FILLCELL_X1 FILLER_18_158 ();
 FILLCELL_X4 FILLER_18_162 ();
 FILLCELL_X4 FILLER_18_33 ();
 FILLCELL_X4 FILLER_18_70 ();
 FILLCELL_X2 FILLER_18_96 ();
 FILLCELL_X16 FILLER_19_1 ();
 FILLCELL_X1 FILLER_19_105 ();
 FILLCELL_X16 FILLER_19_123 ();
 FILLCELL_X2 FILLER_19_139 ();
 FILLCELL_X1 FILLER_19_141 ();
 FILLCELL_X4 FILLER_19_159 ();
 FILLCELL_X2 FILLER_19_163 ();
 FILLCELL_X1 FILLER_19_165 ();
 FILLCELL_X8 FILLER_19_17 ();
 FILLCELL_X4 FILLER_19_25 ();
 FILLCELL_X2 FILLER_19_29 ();
 FILLCELL_X1 FILLER_19_31 ();
 FILLCELL_X1 FILLER_19_49 ();
 FILLCELL_X8 FILLER_19_53 ();
 FILLCELL_X4 FILLER_19_61 ();
 FILLCELL_X2 FILLER_19_65 ();
 FILLCELL_X8 FILLER_19_72 ();
 FILLCELL_X4 FILLER_19_80 ();
 FILLCELL_X32 FILLER_1_1 ();
 FILLCELL_X32 FILLER_1_129 ();
 FILLCELL_X4 FILLER_1_161 ();
 FILLCELL_X1 FILLER_1_165 ();
 FILLCELL_X32 FILLER_1_33 ();
 FILLCELL_X32 FILLER_1_65 ();
 FILLCELL_X32 FILLER_1_97 ();
 FILLCELL_X32 FILLER_20_1 ();
 FILLCELL_X32 FILLER_20_129 ();
 FILLCELL_X4 FILLER_20_161 ();
 FILLCELL_X1 FILLER_20_165 ();
 FILLCELL_X32 FILLER_20_33 ();
 FILLCELL_X32 FILLER_20_65 ();
 FILLCELL_X32 FILLER_20_97 ();
 FILLCELL_X32 FILLER_21_1 ();
 FILLCELL_X32 FILLER_21_101 ();
 FILLCELL_X32 FILLER_21_133 ();
 FILLCELL_X1 FILLER_21_165 ();
 FILLCELL_X32 FILLER_21_33 ();
 FILLCELL_X32 FILLER_21_65 ();
 FILLCELL_X1 FILLER_21_97 ();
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
 FILLCELL_X2 FILLER_6_103 ();
 FILLCELL_X32 FILLER_6_109 ();
 FILLCELL_X16 FILLER_6_141 ();
 FILLCELL_X8 FILLER_6_157 ();
 FILLCELL_X1 FILLER_6_165 ();
 FILLCELL_X32 FILLER_6_33 ();
 FILLCELL_X2 FILLER_6_67 ();
 FILLCELL_X4 FILLER_6_78 ();
 FILLCELL_X2 FILLER_6_87 ();
 FILLCELL_X2 FILLER_6_95 ();
 FILLCELL_X4 FILLER_6_99 ();
 FILLCELL_X32 FILLER_7_1 ();
 FILLCELL_X2 FILLER_7_105 ();
 FILLCELL_X1 FILLER_7_107 ();
 FILLCELL_X2 FILLER_7_123 ();
 FILLCELL_X1 FILLER_7_125 ();
 FILLCELL_X32 FILLER_7_132 ();
 FILLCELL_X2 FILLER_7_164 ();
 FILLCELL_X8 FILLER_7_33 ();
 FILLCELL_X2 FILLER_7_41 ();
 FILLCELL_X1 FILLER_7_43 ();
 FILLCELL_X2 FILLER_7_54 ();
 FILLCELL_X1 FILLER_7_77 ();
 FILLCELL_X32 FILLER_8_1 ();
 FILLCELL_X1 FILLER_8_103 ();
 FILLCELL_X1 FILLER_8_119 ();
 FILLCELL_X1 FILLER_8_123 ();
 FILLCELL_X16 FILLER_8_148 ();
 FILLCELL_X2 FILLER_8_164 ();
 FILLCELL_X8 FILLER_8_33 ();
 FILLCELL_X2 FILLER_8_41 ();
 FILLCELL_X16 FILLER_8_50 ();
 FILLCELL_X2 FILLER_8_66 ();
 FILLCELL_X1 FILLER_8_68 ();
 FILLCELL_X8 FILLER_8_91 ();
 FILLCELL_X4 FILLER_8_99 ();
 FILLCELL_X32 FILLER_9_1 ();
 FILLCELL_X1 FILLER_9_103 ();
 FILLCELL_X8 FILLER_9_106 ();
 FILLCELL_X1 FILLER_9_114 ();
 FILLCELL_X1 FILLER_9_123 ();
 FILLCELL_X4 FILLER_9_134 ();
 FILLCELL_X1 FILLER_9_138 ();
 FILLCELL_X16 FILLER_9_146 ();
 FILLCELL_X4 FILLER_9_162 ();
 FILLCELL_X2 FILLER_9_33 ();
 FILLCELL_X2 FILLER_9_38 ();
 FILLCELL_X4 FILLER_9_43 ();
 FILLCELL_X1 FILLER_9_47 ();
 FILLCELL_X4 FILLER_9_64 ();
 FILLCELL_X1 FILLER_9_90 ();
 FILLCELL_X2 FILLER_9_94 ();
 FILLCELL_X4 FILLER_9_99 ();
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
 NAND2_X2 _132_ (.A1(\counter[2] ),
    .A2(\counter[3] ),
    .ZN(_067_));
 NAND2_X2 _134_ (.A1(\counter[7] ),
    .A2(\counter[4] ),
    .ZN(_069_));
 NOR2_X4 _135_ (.A1(_067_),
    .A2(_069_),
    .ZN(_070_));
 NAND2_X2 _136_ (.A1(\counter[1] ),
    .A2(\counter[0] ),
    .ZN(_071_));
 NAND2_X4 _139_ (.A1(\counter[6] ),
    .A2(\counter[5] ),
    .ZN(_074_));
 NOR2_X4 _140_ (.A1(_074_),
    .A2(_071_),
    .ZN(_075_));
 NAND2_X4 _141_ (.A1(_075_),
    .A2(_070_),
    .ZN(_076_));
 NAND2_X4 _142_ (.A1(_076_),
    .A2(net1),
    .ZN(_004_));
 INV_X2 _143_ (.A(_004_),
    .ZN(_001_));
 INV_X1 _145_ (.A(net3),
    .ZN(_078_));
 INV_X1 _146_ (.A(net49),
    .ZN(_079_));
 NOR2_X1 _147_ (.A1(net48),
    .A2(net46),
    .ZN(_080_));
 NOR2_X1 _148_ (.A1(net45),
    .A2(net44),
    .ZN(_081_));
 NAND2_X1 _149_ (.A1(_080_),
    .A2(_081_),
    .ZN(_082_));
 NOR2_X1 _150_ (.A1(net43),
    .A2(net42),
    .ZN(_083_));
 NOR2_X1 _151_ (.A1(net41),
    .A2(net40),
    .ZN(_084_));
 NAND2_X1 _152_ (.A1(_083_),
    .A2(_084_),
    .ZN(_085_));
 OAI21_X2 _153_ (.A(_079_),
    .B1(_082_),
    .B2(_085_),
    .ZN(_086_));
 NAND2_X4 _154_ (.A1(_086_),
    .A2(net37),
    .ZN(_087_));
 NAND2_X4 _155_ (.A1(_087_),
    .A2(net2),
    .ZN(_088_));
 INV_X4 _156_ (.A(_088_),
    .ZN(_089_));
 OAI21_X1 _157_ (.A(_078_),
    .B1(_089_),
    .B2(net41),
    .ZN(_090_));
 NAND2_X1 _159_ (.A1(net34),
    .A2(net31),
    .ZN(_092_));
 INV_X2 _160_ (.A(_092_),
    .ZN(_093_));
 INV_X2 _161_ (.A(_002_),
    .ZN(_094_));
 AND3_X4 _162_ (.A1(_094_),
    .A2(net33),
    .A3(net52),
    .ZN(_095_));
 INV_X1 _163_ (.A(_011_),
    .ZN(_096_));
 INV_X1 _164_ (.A(net33),
    .ZN(_097_));
 INV_X1 _165_ (.A(_005_),
    .ZN(_098_));
 OAI21_X4 _166_ (.A(_096_),
    .B1(_097_),
    .B2(_098_),
    .ZN(_099_));
 OAI21_X4 _167_ (.A(_093_),
    .B1(_095_),
    .B2(_099_),
    .ZN(_100_));
 INV_X1 _168_ (.A(net35),
    .ZN(_101_));
 INV_X1 _169_ (.A(net34),
    .ZN(_102_));
 INV_X1 _170_ (.A(_013_),
    .ZN(_103_));
 OAI21_X1 _171_ (.A(_101_),
    .B1(_102_),
    .B2(net27),
    .ZN(_104_));
 INV_X1 _172_ (.A(_104_),
    .ZN(_105_));
 NAND2_X2 _173_ (.A1(_105_),
    .A2(_100_),
    .ZN(_106_));
 NAND2_X2 _174_ (.A1(_106_),
    .A2(net29),
    .ZN(_107_));
 INV_X1 _175_ (.A(net29),
    .ZN(_108_));
 NAND3_X1 _176_ (.A1(_100_),
    .A2(_108_),
    .A3(_105_),
    .ZN(_109_));
 AOI21_X2 _177_ (.A(net59),
    .B1(_107_),
    .B2(_109_),
    .ZN(_110_));
 NOR2_X1 _178_ (.A1(_090_),
    .A2(_110_),
    .ZN(_017_));
 OAI21_X1 _179_ (.A(_078_),
    .B1(_089_),
    .B2(net42),
    .ZN(_111_));
 NAND2_X1 _180_ (.A1(_014_),
    .A2(_011_),
    .ZN(_112_));
 NAND2_X2 _181_ (.A1(_103_),
    .A2(_112_),
    .ZN(_113_));
 INV_X1 _182_ (.A(_113_),
    .ZN(_114_));
 NOR2_X1 _183_ (.A1(_005_),
    .A2(_007_),
    .ZN(_115_));
 NAND2_X2 _184_ (.A1(_008_),
    .A2(net48),
    .ZN(_116_));
 NAND2_X4 _185_ (.A1(_116_),
    .A2(_115_),
    .ZN(_117_));
 OR2_X2 _186_ (.A1(_006_),
    .A2(_005_),
    .ZN(_118_));
 NAND2_X4 _187_ (.A1(_117_),
    .A2(_118_),
    .ZN(_119_));
 NAND2_X4 _188_ (.A1(net33),
    .A2(net51),
    .ZN(_120_));
 OAI21_X4 _189_ (.A(_114_),
    .B1(_119_),
    .B2(_120_),
    .ZN(_121_));
 XNOR2_X2 _190_ (.A(_121_),
    .B(net28),
    .ZN(_122_));
 NOR2_X2 _191_ (.A1(_122_),
    .A2(net59),
    .ZN(_123_));
 NOR2_X2 _192_ (.A1(_123_),
    .A2(_111_),
    .ZN(_018_));
 NOR2_X1 _193_ (.A1(_095_),
    .A2(_099_),
    .ZN(_026_));
 XNOR2_X1 _194_ (.A(_026_),
    .B(net30),
    .ZN(_027_));
 NAND2_X1 _195_ (.A1(_027_),
    .A2(_089_),
    .ZN(_028_));
 NAND2_X1 _196_ (.A1(_088_),
    .A2(net43),
    .ZN(_029_));
 AOI21_X1 _197_ (.A(net3),
    .B1(_028_),
    .B2(_029_),
    .ZN(_019_));
 XNOR2_X2 _198_ (.A(net25),
    .B(net32),
    .ZN(_030_));
 NAND2_X2 _199_ (.A1(_030_),
    .A2(_089_),
    .ZN(_031_));
 NAND2_X1 _200_ (.A1(_088_),
    .A2(net44),
    .ZN(_032_));
 AOI21_X2 _201_ (.A(net3),
    .B1(_031_),
    .B2(_032_),
    .ZN(_020_));
 XNOR2_X1 _202_ (.A(net26),
    .B(net36),
    .ZN(_033_));
 NAND2_X1 _203_ (.A1(_033_),
    .A2(_089_),
    .ZN(_034_));
 NAND2_X1 _204_ (.A1(_088_),
    .A2(net45),
    .ZN(_035_));
 AOI21_X1 _205_ (.A(net3),
    .B1(_034_),
    .B2(_035_),
    .ZN(_021_));
 OR2_X2 _206_ (.A1(net59),
    .A2(_003_),
    .ZN(_036_));
 NAND2_X1 _207_ (.A1(net59),
    .A2(net46),
    .ZN(_037_));
 AOI21_X1 _208_ (.A(net3),
    .B1(_036_),
    .B2(_037_),
    .ZN(_022_));
 OAI21_X1 _209_ (.A(_078_),
    .B1(net59),
    .B2(net47),
    .ZN(_038_));
 NOR2_X1 _210_ (.A1(_089_),
    .A2(net48),
    .ZN(_039_));
 NOR2_X1 _211_ (.A1(_038_),
    .A2(_039_),
    .ZN(_023_));
 OR3_X1 _212_ (.A1(net42),
    .A2(net41),
    .A3(net40),
    .ZN(_040_));
 INV_X1 _213_ (.A(net2),
    .ZN(_041_));
 OAI21_X2 _214_ (.A(_078_),
    .B1(_040_),
    .B2(_041_),
    .ZN(_042_));
 INV_X1 _215_ (.A(net4),
    .ZN(_043_));
 NAND4_X1 _216_ (.A1(net2),
    .A2(net42),
    .A3(net41),
    .A4(net40),
    .ZN(_044_));
 AOI21_X1 _217_ (.A(_042_),
    .B1(_043_),
    .B2(_044_),
    .ZN(_024_));
 INV_X1 _218_ (.A(net40),
    .ZN(_045_));
 NAND2_X1 _219_ (.A1(net37),
    .A2(_045_),
    .ZN(_046_));
 NAND3_X1 _220_ (.A1(net38),
    .A2(net40),
    .A3(net49),
    .ZN(_047_));
 NAND2_X1 _221_ (.A1(_046_),
    .A2(_047_),
    .ZN(_048_));
 NAND2_X2 _222_ (.A1(_016_),
    .A2(_010_),
    .ZN(_049_));
 INV_X2 _223_ (.A(_049_),
    .ZN(_050_));
 NAND2_X1 _224_ (.A1(_050_),
    .A2(_113_),
    .ZN(_051_));
 NAND2_X1 _225_ (.A1(_016_),
    .A2(_009_),
    .ZN(_052_));
 INV_X1 _226_ (.A(_015_),
    .ZN(_053_));
 NAND2_X1 _227_ (.A1(_052_),
    .A2(_053_),
    .ZN(_054_));
 INV_X1 _228_ (.A(_054_),
    .ZN(_055_));
 NAND2_X1 _229_ (.A1(_055_),
    .A2(_051_),
    .ZN(_056_));
 INV_X2 _230_ (.A(_056_),
    .ZN(_057_));
 NOR2_X4 _231_ (.A1(_120_),
    .A2(_049_),
    .ZN(_058_));
 NAND3_X4 _232_ (.A1(_058_),
    .A2(net69),
    .A3(net55),
    .ZN(_059_));
 NAND2_X4 _233_ (.A1(_059_),
    .A2(_057_),
    .ZN(_060_));
 INV_X2 _234_ (.A(_060_),
    .ZN(_061_));
 NAND2_X2 _235_ (.A1(_061_),
    .A2(_048_),
    .ZN(_062_));
 NAND3_X2 _236_ (.A1(_046_),
    .A2(_060_),
    .A3(_047_),
    .ZN(_063_));
 NAND3_X2 _237_ (.A1(_062_),
    .A2(_063_),
    .A3(_089_),
    .ZN(_064_));
 AOI21_X1 _238_ (.A(net3),
    .B1(_088_),
    .B2(net39),
    .ZN(_065_));
 NAND2_X2 _239_ (.A1(_064_),
    .A2(_065_),
    .ZN(_066_));
 INV_X1 _240_ (.A(_066_),
    .ZN(_025_));
 FA_X1 _241_ (.A(_000_),
    .B(_131_),
    .CI(_001_),
    .CO(_002_),
    .S(_003_));
 HA_X1 _242_ (.A(net45),
    .B(_004_),
    .CO(_005_),
    .S(_006_));
 HA_X1 _243_ (.A(_004_),
    .B(net46),
    .CO(_007_),
    .S(_008_));
 HA_X1 _244_ (.A(net42),
    .B(_004_),
    .CO(_009_),
    .S(_010_));
 HA_X1 _245_ (.A(net44),
    .B(_004_),
    .CO(_011_),
    .S(_012_));
 HA_X1 _246_ (.A(net43),
    .B(_004_),
    .CO(_013_),
    .S(_014_));
 HA_X1 _247_ (.A(net41),
    .B(_004_),
    .CO(_015_),
    .S(_016_));
 DFF_X1 \bitOut$_SDFFE_PP0P_  (.D(_024_),
    .CK(clknet_1_1__leaf_clk),
    .Q(net4),
    .QN(_125_));
 CLKBUF_X3 clkbuf_0_clk (.A(clk),
    .Z(clknet_0_clk));
 CLKBUF_X3 clkbuf_1_0__f_clk (.A(clknet_0_clk),
    .Z(clknet_1_0__leaf_clk));
 CLKBUF_X3 clkbuf_1_1__f_clk (.A(clknet_0_clk),
    .Z(clknet_1_1__leaf_clk));
 CLKBUF_X1 clkload0 (.A(clknet_1_1__leaf_clk));
 NAND2_X4 clone59 (.A1(_087_),
    .A2(net2),
    .ZN(net59));
 DFF_X1 \counter[0]$_SDFFE_PP0P_  (.D(_023_),
    .CK(clknet_1_0__leaf_clk),
    .Q(\counter[0] ),
    .QN(_000_));
 DFF_X1 \counter[1]$_SDFFE_PP0P_  (.D(_022_),
    .CK(clknet_1_0__leaf_clk),
    .Q(\counter[1] ),
    .QN(_131_));
 DFF_X1 \counter[2]$_SDFFE_PP0P_  (.D(_021_),
    .CK(clknet_1_0__leaf_clk),
    .Q(\counter[2] ),
    .QN(_126_));
 DFF_X1 \counter[3]$_SDFFE_PP0P_  (.D(_020_),
    .CK(clknet_1_0__leaf_clk),
    .Q(\counter[3] ),
    .QN(_127_));
 DFF_X1 \counter[4]$_SDFFE_PP0P_  (.D(_019_),
    .CK(clknet_1_0__leaf_clk),
    .Q(\counter[4] ),
    .QN(_128_));
 DFF_X1 \counter[5]$_SDFFE_PP0P_  (.D(_018_),
    .CK(clknet_1_1__leaf_clk),
    .Q(\counter[5] ),
    .QN(_129_));
 DFF_X1 \counter[6]$_SDFFE_PP0P_  (.D(_017_),
    .CK(clknet_1_1__leaf_clk),
    .Q(\counter[6] ),
    .QN(_130_));
 DFF_X1 \counter[7]$_SDFFE_PP0P_  (.D(_025_),
    .CK(clknet_1_1__leaf_clk),
    .Q(\counter[7] ),
    .QN(_124_));
 BUF_X1 input1 (.A(bitIn),
    .Z(net1));
 BUF_X1 input2 (.A(en),
    .Z(net2));
 BUF_X1 input3 (.A(rst),
    .Z(net3));
 BUF_X1 output4 (.A(net4),
    .Z(bitOut));
 BUF_X4 place25 (.A(_119_),
    .Z(net25));
 BUF_X1 place26 (.A(_002_),
    .Z(net26));
 BUF_X2 place27 (.A(_103_),
    .Z(net27));
 BUF_X1 place28 (.A(_102_),
    .Z(net28));
 BUF_X1 place29 (.A(net68),
    .Z(net29));
 BUF_X1 place30 (.A(net50),
    .Z(net30));
 BUF_X1 place31 (.A(_014_),
    .Z(net31));
 BUF_X1 place32 (.A(net33),
    .Z(net32));
 BUF_X4 place33 (.A(_012_),
    .Z(net33));
 BUF_X2 place34 (.A(_010_),
    .Z(net34));
 BUF_X1 place35 (.A(_009_),
    .Z(net35));
 BUF_X2 place36 (.A(net52),
    .Z(net36));
 BUF_X4 place37 (.A(net58),
    .Z(net37));
 BUF_X1 place38 (.A(_076_),
    .Z(net38));
 BUF_X1 place39 (.A(_045_),
    .Z(net39));
 BUF_X1 place40 (.A(\counter[7] ),
    .Z(net40));
 BUF_X1 place41 (.A(\counter[6] ),
    .Z(net41));
 BUF_X2 place42 (.A(\counter[5] ),
    .Z(net42));
 BUF_X1 place43 (.A(\counter[4] ),
    .Z(net43));
 BUF_X1 place44 (.A(\counter[3] ),
    .Z(net44));
 BUF_X1 place45 (.A(\counter[2] ),
    .Z(net45));
 BUF_X1 place46 (.A(\counter[1] ),
    .Z(net46));
 BUF_X1 place47 (.A(_000_),
    .Z(net47));
 BUF_X1 place48 (.A(\counter[0] ),
    .Z(net48));
 BUF_X1 place49 (.A(net1),
    .Z(net49));
 BUF_X1 rebuffer50 (.A(net51),
    .Z(net50));
 BUF_X2 rebuffer51 (.A(_014_),
    .Z(net51));
 BUF_X2 rebuffer52 (.A(_006_),
    .Z(net52));
 BUF_X4 rebuffer55 (.A(_118_),
    .Z(net55));
 BUF_X2 rebuffer58 (.A(net60),
    .Z(net58));
 BUF_X2 rebuffer60 (.A(net81),
    .Z(net60));
 BUF_X1 rebuffer68 (.A(_016_),
    .Z(net68));
 BUF_X4 rebuffer69 (.A(_117_),
    .Z(net69));
 BUF_X1 rebuffer81 (.A(_004_),
    .Z(net81));
endmodule
