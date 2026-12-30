"""Règle firmware/g474/g474.ioc d'après la carte : repart du fichier actuel, le fait relire et enregistrer par STM32CubeMX, puis liste les réglages refusés.
D:/Tools/mcp/stm32cubemx-mcp/venv/Scripts/python.exe -X utf8 outils/cubemx.py [--essai]"""
import os, pathlib, re, shutil, sys, tempfile
W = str(pathlib.Path(__file__).resolve().parents[1]); os.environ["CUBEMX_MCP_ALLOWED_ROOTS"] = W; os.environ["CUBEMX_MCP_CUBEMX_PATH"] = os.path.expanduser("~/AppData/Local/Programs/STM32CubeMX/STM32CubeMX.exe")
from stm32cubemx_mcp.server import _settings
from stm32cubemx_mcp.cubemx import run_cubemx_script
F = W+"/firmware/g474/g474.ioc"; lire = lambda f: dict(l.split("=", 1) for l in open(f, encoding="utf-8").read().splitlines() if "=" in l)
E = lire(F); DEMANDE = {}
src = open(W+"/outils/schema.py", encoding="utf-8").read(); i = src.index("G474 = {"); G = {}; exec(src[i:src.index("}\n", i)+1], G); G = G["G474"]
def met(k, v): E[k] = DEMANDE[k] = str(v)
def ip(nom, **r):
    for k, v in r.items(): met(f"{nom}.{k}", v)
    E[f"{nom}.IPParameters"] = ",".join(dict.fromkeys(list(filter(None, E.get(f"{nom}.IPParameters", "").split(",")))+list(r)))
def broche(p, signal, mode=None, **g):
    for k in [k for k in E if k.startswith(p+".")]: del E[k]
    met(p+".Signal", signal); met(p+".GPIO_Label", re.sub(r"\W", "", G[p])); E[p+".Locked"] = "true"
    if mode: met(p+".Mode", mode)
    for k, v in g.items(): met(f"{p}.{k}", v)
    E[p+".GPIOParameters"] = ",".join(["GPIO_Label", *g])
def partage(p, *confs):   # broche analogique reliée à plusieurs périphériques
    s = f"SharedAnalog_{p}"
    for k in [k for k in E if k.startswith(f"SH.{s}.")]: del E[k]
    for i, c in enumerate(confs): met(f"SH.{s}.{i}", c)
    E[f"SH.{s}.ConfNb"] = str(len(confs))
# puce réellement achetée, broches déplacées par la version 0.5
met("Mcu.CPN", "STM32G474VET6")
for k in [k for k in E if k.startswith(("PA0.", "PA3.", "PA7.", "PE2.", "PE3.", "SH.SharedAnalog_PA3.", "SH.SharedAnalog_PA7."))]: del E[k]
broche("PC5", "SharedAnalog_PC5"); partage("PC5", "OPAMP1_VINM1", "OPAMP1_VINM,Standalone"); broche("PD15", "GPIO_Input"); broche("PD9", "ADC4_IN13", "IN13-Single-Ended"); broche("PB0", "ADC3_IN12", "IN12-Single-Ended"); broche("PC0", "ADC1_IN6", "IN6-Single-Ended")
met("SH.S_TIM4_CH1.0", "TIM4_CH1,Encoder_Interface"); met("SH.S_TIM4_CH2.0", "TIM4_CH2,Encoder_Interface"); partage("PA2", "OPAMP1_VOUT,Standalone", "ADC1_IN3,IN3-Single-Ended"); partage("PC1", "ADC2_IN7,IN7-Single-Ended", "COMP3_INP,INP")
for p in ("PA8", "PA9", "PC8", "PC9"): broche(p, "HRTIM1_CH"+{"PA8": "A1", "PA9": "A2", "PC8": "E1", "PC9": "E2"}[p], "Output_TA1TA2" if p[1] == "A" else "Output_TE1TE2")
broche("PB12", "HRTIM1_CHC1", "Output_TC1"); broche("PB15", "HRTIM1_CHD2", "Output_TD2"); broche("PA10", "HRTIM1_CHB1", "Output_TB1"); broche("PB9", "GPIO_Output"); broche("PD10", "GPIO_Output"); broche("PD11", "GPIO_Output")
for p in ("PB10", "PB11", "PB13", "PB14", "PD14"): G[p] = "REPOS_"+p; broche(p, "GPIO_Output")   # tenues à 0 : ES0430 2.8.1, elles perturbent la référence interne si elles commutent
for p in ("PC6", "PC7", "PA8", "PA9", "PC8", "PC9"):   # fronts rapides pour les transistors, repos imposé pendant le démarrage
    haut = p == "PC6"; met(p+".GPIO_PuPd", "GPIO_PULLUP" if haut else "GPIO_PULLDOWN"); met(p+".GPIO_Speed", "GPIO_SPEED_FREQ_MEDIUM" if p in ("PC6", "PC7") else "GPIO_SPEED_FREQ_VERY_HIGH"); E[p+".GPIOParameters"] = "GPIO_Label,GPIO_PuPd,GPIO_Speed"
B = "SAI_A_Master"   # INMP441 : I2S, 24 bits utiles dans 32, 48 kHz, voie gauche
ip("SAI1", **{f"AudioMode-{B}": "SAI_MODEMASTER_RX", f"InitProtocol-{B}": "Enable", f"VirtualProtocol-{B}": "VM_BASIC_PROTOCOL", f"BasicDataSize-{B}": "SAI_PROTOCOL_DATASIZE_32BIT", f"AudioFrequency-{B}": "SAI_AUDIO_FREQUENCY_48K"})
ip("FDCAN1", NominalPrescaler=17, NominalTimeSeg1=15, NominalTimeSeg2=4, NominalSyncJumpWidth=4)   # 170 MHz / 17 / 20 = 500 kbit/s, échantillon à 80 %
ip("SPI3", BaudRatePrescaler="SPI_BAUDRATEPRESCALER_16")   # 10,6 MHz sur la barrette d'extension
ip("QUADSPI1", ClockPrescaler=2, FlashSize=22, ChipSelectHighTime="QSPI_CS_HIGH_TIME_4_CYCLE", SampleShifting="QSPI_SAMPLE_SHIFTING_HALFCYCLE", FifoThreshold=4)   # W25Q64 : 2^23 octets, 56,7 MHz
ip("TIM4", EncoderMode="TIM_ENCODERMODE_TI12", IC1Filter=15, IC2Filter=15, Period=65535)
# ADC à 42,5 MHz (340 / 8) : par défaut CubeMX met 85 MHz, au-delà des 52 de la fiche. Horloge asynchrone non divisée : l'autre choix permis par ES0430 2.7.11, synchrone / 4, impose un déclencheur calé sur 4 cycles, or 200 kHz en font 850
ip("RCC", ADC12CLockSelection="RCC_ADC12CLKSOURCE_PLL", ADC345CLockSelection="RCC_ADC345CLKSOURCE_PLL", PLLP="RCC_PLLP_DIV8")
# une voie lente par ADC. AIN1 et AIN2 ont chacune le leur : sur l'ADC1 ou 2, le condensateur d'échantillonnage porterait leur tension dans les mesures du convertisseur (simulation/echantillonnage.py)
for a, voie, temps in (("ADC1", 6, 92), ("ADC2", 7, 12), ("ADC3", 12, 47), ("ADC4", 13, 47)):
    ip(a, ClockPrescaler="ADC_CLOCK_ASYNC_DIV1", NbrOfConversionFlag=1, **{k+r"-0\#ChannelRegularConversion": v for k, v in {"Rank": 1, "Channel": f"ADC_CHANNEL_{voie}", "SamplingTime": f"ADC_SAMPLETIME_{temps}CYCLES_5", "OffsetNumber": "ADC_OFFSET_NONE"}.items()})
# à chaque période, sur ordre du timer, l'ADC1 mesure deux fois le courant de bobine (IN3 : régulation, puis alarme dans le temps mort) et l'ADC2 la tension de sortie (IN7).
# Hors de +/- 3 A : alarme 1 de l'ADC1, événement 1, défaut 1. Sortie sous le seuil bas : alarme 1 de l'ADC2, événement 4, défaut 4. Les quatre transistors s'ouvrent sans programme.
# Le seuil bas de la sortie reste à 0 ici (sinon pas de démarrage) : le programme le met à la moitié de la consigne. Preuve : simulation/court_circuit.py
seuil = lambda a: round((1.49+.2*a)/2.9*4095)
def alarme(adc, voie, n, bas, haut):
    j = {f"{k}-{r}"+r"\#ChannelInjectedConversion": v for r in range(1, n+1) for k, v in {"InjectedChannel": voie, "InjectedRank": r, "InjectedSamplingTime": "ADC_SAMPLETIME_12CYCLES_5"}.items()}
    ip(adc, EnableInjectedConversion="ENABLE", InjNumberOfConversion=n, ExternalTrigInjecConv="ADC_EXTERNALTRIGINJEC_HRTIM_TRG2", ExternalTrigInjecConvEdge="ADC_EXTERNALTRIGINJECCONV_EDGE_RISING", **j,
       EnableAnalogWatchDog1="true", WatchdogMode="ADC_ANALOGWATCHDOG_SINGLE_INJEC", WatchdogChannel=voie, AWD1HighThreshold=haut, AWD1LowThreshold=bas)
alarme("ADC1", "ADC_CHANNEL_3", 2, seuil(-3), seuil(3)); alarme("ADC2", "ADC_CHANNEL_7", 1, 0, 4095)
ip("COMP3", InvertingInput="COMP_INPUT_MINUS_DAC3_CH1", Hysteresis="COMP_HYSTERESIS_20MV")   # surtension de sortie, seuil donné par le DAC3 interne
met("VP_DAC3_VS_DACI1.Mode", "DAC_OUT1_Int"); met("VP_DAC3_VS_DACI1.Signal", "DAC3_VS_DACI1")
for k in [k for k in E if k.startswith("HRTIM1.")]: del E[k]   # réglages des anciens timers
ip("HRTIM1", **{f"Periode_T{t}": 27200 for t in "AE"}, **{f"PrescalerRatio_T{t}": "HRTIM_PRESCALERRATIO_MUL32" for t in "AE"})   # 170 MHz x 32 / 27200 = 200 kHz
for t, x, montee in (("A", "Output_TA1TA2", "0x88"), ("E", "Output_TE1TE2", "0x55")):   # convertisseur : 0x88 = 800 ns après Q302, 0x55 = 500 ns ailleurs ; COMP3 (défaut 5) ouvre tout
    ip("HRTIM1", **{f"{k}-{x}": v for k, v in {"DeadTimeInsertion": "HRTIM_TIMDEADTIMEINSERTION_ENABLED", "Deadtimeconfig": f"HRTIM_TIMERINDEX_TIMER_{t}", "PrescalerDead": "HRTIM_TIMDEADTIME_PRESCALERRATIO_DIV1", "RisingValue": montee, "FallingValue": "0x55", "NumberFaultEnable": 3, "FaultEnable_Source1": "HRTIM_TIMFAULTENABLE_FAULT5", "FaultEnable_Source2": "HRTIM_TIMFAULTENABLE_FAULT1", "FaultEnable_Source3": "HRTIM_TIMFAULTENABLE_FAULT4", "FaultLevel1": "HRTIM_OUTPUTFAULTLEVEL_INACTIVE", "FaultLevel2": "HRTIM_OUTPUTFAULTLEVEL_INACTIVE"}.items()})
    ip("HRTIM1", **{f"{k}-{x}": v for k, v in {"NumberSetSource1": 1, "SetOutput1_Source1": "HRTIM_OUTPUTSET_TIMPER", "NumberResetSource1": 1, "ResetOutput1_Source1": "HRTIM_OUTPUTRESET_TIMCMP1"}.items()})
    # rapport cyclique de départ sans danger : Q301 jamais passant, Q303 toujours (comparateur au-delà de la période)
    ip("HRTIM1", **{f"{k}-{x}": v for k, v in {"CompareUnit1": "HRTIM_COMPAREUNIT_1", "CompareValue1": "0x0" if t == "A" else "0xFFDF"}.items()})
# déclencheur 2 des ADC : comparateur 2 du timer A, 1,1 us avant la fin de la période (abaisseur et mixte ; le programme l'avance de 0,5 us en élévateur)
ip("HRTIM1", **{"CompareUnit2-Output_TA1TA2": "HRTIM_COMPAREUNIT_2", "CompareValue2-Output_TA1TA2": hex(27200-round(1.1e-6*170e6*32))}, ADCTrigger_Id2="HRTIM_ADCTRIGGER_2", ORingUpdateSource_ADCTrigger2="HRTIM_ADCTRIGGERUPDATE_TIMER_A", NumberADCTriggerSource2=1, ADCTrigger2_Source1="HRTIM_ADCTRIGGEREVENT24_TIMERA_CMP2")
ip("HRTIM1", **{"Polarity1-Output_TF1TF2": "HRTIM_OUTPUTPOLARITY_LOW", "IdleLevel1-Output_TF1TF2": "HRTIM_OUTPUTIDLELEVEL_INACTIVE", "IdleLevel2-Output_TF1TF2": "HRTIM_OUTPUTIDLELEVEL_INACTIVE"})   # ampli : PC6 commande un transistor P, bloqué à l'état haut
ip("HRTIM1", Fault_Line5="HRTIM_FAULT_5", Source_FaultLine5="HRTIM_FAULTSOURCE_INTERNAL", Polarity_FaultLine5="HRTIM_FAULTPOLARITY_HIGH", Fault_Line1="HRTIM_FAULT_1", Source_FaultLine1="HRTIM_FAULTSOURCE_EEVINPUT", Polarity_FaultLine1="HRTIM_FAULTPOLARITY_HIGH", Event_EEV1="HRTIM_EVENT_1", Source_EEV1="HRTIM_EEV1SRC_ADC1_AWD1",
   Fault_Line4="HRTIM_FAULT_4", Source_FaultLine4="HRTIM_FAULTSOURCE_EEVINPUT", Polarity_FaultLine4="HRTIM_FAULTPOLARITY_HIGH", Event_EEV4="HRTIM_EVENT_4", Source_EEV4="HRTIM_EEV4SRC_ADC2_AWD1")
for p, n in G.items():   # étiquettes à jour
    q = {"PF0": "PF0-OSC_IN", "PF1": "PF1-OSC_OUT"}.get(p, p)
    if q+".GPIO_Label" in E: E[q+".GPIO_Label"] = re.sub(r"[^A-Za-z0-9_]", "", n.replace("+", "P").replace("-", "N"))
P = sorted({v for k, v in E.items() if re.match(r"Mcu\.Pin\d+$", k) and v not in ("PA0", "PA3", "PA7", "PE2", "PE3")} | {"PD9", "PB0", "PD10", "PD11", "PC5", "PD15", "PA10", "PB9", "PB10", "PB11", "PD14", "VP_DAC3_VS_DACI1"}); E = {k: v for k, v in E.items() if not re.match(r"Mcu\.Pin(\d+|sNb)$", k)}; E.update({f"Mcu.Pin{i}": p for i, p in enumerate(P)}); E["Mcu.PinsNb"] = str(len(P))
I = [v for k, v in E.items() if re.match(r"Mcu\.IP\d+$", k)]+["ADC1", "ADC2", "ADC3", "ADC4", "TIM4", "DAC3"]; I = list(dict.fromkeys(I)); E = {k: v for k, v in E.items() if not re.match(r"Mcu\.IP(\d+|Nb)$", k)}; E.update({f"Mcu.IP{i}": p for i, p in enumerate(I)}); E["Mcu.IPNb"] = str(len(I))
base = "".join(f.read_text(encoding="utf-8", errors="ignore") for f in pathlib.Path(os.environ["CUBEMX_MCP_CUBEMX_PATH"]).parent.glob("db/mcu/IP/*_Modes.xml"))   # CubeMX refuse un nom inconnu mais garde une valeur fausse
faux = {k: v for k, v in DEMANDE.items() if re.fullmatch(r"(HRTIM|ADC|RCC|SAI|SPI|QSPI|TIM|COMP|GPIO|VM)_[A-Z0-9_]+", v) and v not in ("GPIO_Input", "GPIO_Output") and f'"{v}"' not in base and f">{v}<" not in base}; assert not faux, f"valeurs inconnues de CubeMX : {faux}"
t = pathlib.Path(tempfile.mkdtemp(dir=os.environ.get("TEMP"))); (t/"plan.ioc").write_text("#MicroXplorer Configuration settings - do not modify\n"+"".join(f"{k}={v}\n" for k, v in sorted(E.items())), encoding="utf-8", newline="\n")
run_cubemx_script([f'config load "{t/"plan.ioc"}"', f'config saveas "{t/"g474.ioc"}"', "exit"], _settings(), t)
R = lire(t/"g474.ioc"); perdus = {k: (v, R.get(k)) for k, v in DEMANDE.items() if R.get(k) != v}
print("puce", R.get("Mcu.CPN"), "| broches", R.get("Mcu.PinsNb"), "| périphériques", sorted(v for k, v in R.items() if re.match(r"Mcu\.IP\d+$", k)))
print("horloges : ", {k: R.get("RCC."+k) for k in ("SYSCLKFreq_VALUE", "HRTIM1Freq_Value", "USBFreq_Value", "SAI1Freq_Value", "ADC12Freq_Value", "ADC345Freq_Value", "PLLPoutputFreq_Value")}); print("refusés ou modifiés par CubeMX :", *(f"\n  {k} : {a} -> {b}" for k, (a, b) in perdus.items()))
if "--essai" not in sys.argv: shutil.copy(t/"g474.ioc", F); print("enregistré")
