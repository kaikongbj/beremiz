TYPE
  LOGLEVEL : (CRITICAL, WARNING, INFO, DEBUG) := INFO;
END_TYPE

FUNCTION_BLOCK LOGGER
  VAR_INPUT
    TRIG : BOOL;
    MSG : STRING;
    LEVEL : LOGLEVEL := INFO;
  END_VAR
  VAR
    TRIG0 : BOOL;
  END_VAR

  IF TRIG AND NOT TRIG0 THEN
  {{
   LogMessage(GetFbVar(LEVEL),(char*)GetFbVar(MSG, .body),GetFbVar(MSG, .len));
  }}
  END_IF;
  TRIG0:=TRIG;
END_FUNCTION_BLOCK



FUNCTION_BLOCK EtherLabSDOUpload
  VAR_INPUT
    EXECUTE : BOOL;
    POS : INT;
    INDEX : UINT;
    SUBINDEX : USINT;
    VARSIZE : USINT;
  END_VAR
  VAR_OUTPUT
    ACK : BOOL;
    VALID : BOOL;
    VALUE : STRING;
  END_VAR
  VAR
    EXECUTE0 : BOOL;
    STATE : INT := 0;
  END_VAR

  {extern int AcquireSDOLock();}
  {extern int HasAnswer();}
  {extern void ReleaseSDOLock();}
  CASE STATE OF
    0:
      IF EXECUTE AND NOT EXECUTE0 THEN
        STATE := 1;
        ACK := 0;
        VALID := 0;
        VALUE := 'None';
      END_IF;
    1:
      {if (AcquireSDOLock()) __SET_VAR(data__->,STATE,, 2)}
    2:
    {{
    int res=plc_rte->soem->SDOUpload(GetFbVar(POS), GetFbVar(INDEX), GetFbVar(SUBINDEX), GetFbVar(VARSIZE),GetFbVar(VALUE).body);
    if(res<0){
    __SET_VAR(data__->,VALID,, 0);
    }
    else{
    __SET_VAR(data__->,VALID,, 1);
    }
    }}
        STATE := 3;
    3:
      {if (HasAnswer()) __SET_VAR(data__->,STATE,, 4)}
    4:
        ACK := 1;
  (*      VALUE := PY1.RESULT;*)
  (*      VALID := NE(VALUE, 'None');*)
        STATE := 0;
        {ReleaseSDOLock();}
  ELSE
    STATE := 0;
  END_CASE;

  EXECUTE0 := EXECUTE;
END_FUNCTION_BLOCK

FUNCTION_BLOCK EtherLabSDODownload
  VAR_INPUT
    EXECUTE : BOOL;
    POS : INT;
    INDEX : UINT;
    SUBINDEX : USINT;
    VARSIZE : USINT;
    VALUE : STRING;
  END_VAR
  VAR_OUTPUT
    ACK : BOOL;
    ERROR : BOOL;
  END_VAR
  VAR
    EXECUTE0 : BOOL;
    STATE : INT := 0;
  END_VAR

  {extern int AcquireSDOLock();}
  {extern int HasAnswer();}
  {extern void ReleaseSDOLock();}
  CASE STATE OF
    0:
      IF EXECUTE AND NOT EXECUTE0 THEN
        STATE := 1;
        ACK := 0;
        ERROR := 0;
      END_IF;
    1:
      {if (AcquireSDOLock()) __SET_VAR(data__->,STATE,, 2)}
    2:
    {{
    int res=plc_rte->soem->SDODownload(GetFbVar(POS), GetFbVar(INDEX), GetFbVar(SUBINDEX), GetFbVar(VARSIZE), GetFbVar(VALUE).body);
    if(res<0){
    __SET_VAR(data__->,ERROR,, 1);
    }
    else{
     __SET_VAR(data__->,ERROR,, 0);
    }
    }}
        STATE := 3;
    3:
      {if (HasAnswer()) __SET_VAR(data__->,STATE,, 4)}
    4:
        ACK := 1;
  (*      ERROR := EQ(PY1.RESULT, 'False');*)
        STATE := 0;
        {ReleaseSDOLock();}
  ELSE
    STATE := 0;
  END_CASE;
  EXECUTE0 := EXECUTE;
END_FUNCTION_BLOCK

FUNCTION_BLOCK EtherLabSetTorqueLimit
  VAR_INPUT
    Pos : INT;
    Execute : BOOL;
    TorqueLimitPos : UINT;
    TorqueLimitNeg : UINT;
  END_VAR
  VAR_OUTPUT
    Done : BOOL;
    Busy : BOOL;
    Error : BOOL;
    ErrorID : WORD;
  END_VAR
  VAR
    EtherLabSDOUpload0 : EtherLabSDODownload;
    EtherLabSDOUpload1 : EtherLabSDODownload;
    RS0 : RS;
    _TMP_AND16_OUT : BOOL;
    _TMP_AND19_OUT : BOOL;
    _TMP_UINT_TO_STRING25_OUT : STRING;
    _TMP_OR18_OUT : BOOL;
    _TMP_UINT_TO_STRING12_OUT : STRING;
  END_VAR

  _TMP_AND16_OUT := AND(EtherLabSDOUpload0.ACK, EtherLabSDOUpload1.ACK);
  Done := _TMP_AND16_OUT;
  _TMP_AND19_OUT := AND(_TMP_AND16_OUT, _TMP_OR18_OUT);
  Error := _TMP_AND19_OUT;
  RS0(S := Execute, R1 := Done);
  Busy := RS0.Q1;
  EtherLabSDOUpload0(EXECUTE := Execute, POS := Pos, INDEX := 16#60E0, SUBINDEX := 0, VALUE := _TMP_UINT_TO_STRING25_OUT);
  _TMP_UINT_TO_STRING25_OUT := UINT_TO_STRING(TorqueLimitPos);
  _TMP_OR18_OUT := OR(EtherLabSDOUpload0.ERROR, EtherLabSDOUpload1.ERROR);
  EtherLabSDOUpload1(EXECUTE := Execute, POS := Pos, INDEX := 16#60E1, SUBINDEX := 0, VALUE := _TMP_UINT_TO_STRING12_OUT);
  _TMP_UINT_TO_STRING12_OUT := UINT_TO_STRING(TorqueLimitNeg);
END_FUNCTION_BLOCK

FUNCTION_BLOCK EtherLabGetTorqueLimit
  VAR_INPUT
    Pos : INT;
    Execute : BOOL;
  END_VAR
  VAR_OUTPUT
    Done : BOOL;
    Busy : BOOL;
    Error : BOOL;
    ErrorID : WORD;
    TorqueLimitPos : UINT;
    TorqueLimitNeg : UINT;
  END_VAR
  VAR
    EtherLabSDOUpload0 : EtherLabSDOUpload;
    EtherLabSDOUpload1 : EtherLabSDOUpload;
    RS0 : RS;
    _TMP_AND16_OUT : BOOL;
    _TMP_STRING_TO_UINT12_OUT : UINT;
    _TMP_AND19_OUT : BOOL;
    _TMP_STRING_TO_UINT13_OUT : UINT;
    _TMP_OR18_OUT : BOOL;
  END_VAR

  _TMP_AND16_OUT := AND(EtherLabSDOUpload0.ACK, EtherLabSDOUpload1.ACK);
  Done := _TMP_AND16_OUT;
  _TMP_STRING_TO_UINT12_OUT := STRING_TO_UINT(EtherLabSDOUpload0.VALUE);
  TorqueLimitPos := _TMP_STRING_TO_UINT12_OUT;
  _TMP_AND19_OUT := AND(_TMP_AND16_OUT, _TMP_OR18_OUT);
  Error := _TMP_AND19_OUT;
  _TMP_STRING_TO_UINT13_OUT := STRING_TO_UINT(EtherLabSDOUpload1.VALUE);
  TorqueLimitNeg := _TMP_STRING_TO_UINT13_OUT;
  RS0(S := Execute, R1 := Done);
  Busy := RS0.Q1;
  EtherLabSDOUpload0(EXECUTE := Execute, POS := Pos, INDEX := 16#60E0, SUBINDEX := 0);
  _TMP_OR18_OUT := OR(NOT(EtherLabSDOUpload0.VALID), NOT(EtherLabSDOUpload1.VALID));
  EtherLabSDOUpload1(EXECUTE := Execute, POS := Pos, INDEX := 16#60E1, SUBINDEX := 0);
END_FUNCTION_BLOCK






FUNCTION_BLOCK python_eval
  VAR_INPUT
    TRIG : BOOL;
    CODE : STRING;
  END_VAR
  VAR_OUTPUT
    ACK : BOOL;
    RESULT : STRING;
  END_VAR
  VAR
    STATE : DWORD;
    BUFFER : STRING;
    PREBUFFER : STRING;
    TRIGM1 : BOOL;
    TRIGGED : BOOL;
  END_VAR

  {extern void __PythonEvalFB(int, PYTHON_EVAL*);__PythonEvalFB(0, data__);}
END_FUNCTION_BLOCK

FUNCTION_BLOCK python_poll
  VAR_INPUT
    TRIG : BOOL;
    CODE : STRING;
  END_VAR
  VAR_OUTPUT
    ACK : BOOL;
    RESULT : STRING;
  END_VAR
  VAR
    STATE : DWORD;
    BUFFER : STRING;
    PREBUFFER : STRING;
    TRIGM1 : BOOL;
    TRIGGED : BOOL;
  END_VAR

  {extern void __PythonEvalFB(int, PYTHON_EVAL*);__PythonEvalFB(1,(PYTHON_EVAL*)(void*)data__);}
END_FUNCTION_BLOCK

FUNCTION_BLOCK python_gear
  VAR_INPUT
    N : UINT;
    TRIG : BOOL;
    CODE : STRING;
  END_VAR
  VAR_OUTPUT
    ACK : BOOL;
    RESULT : STRING;
  END_VAR
  VAR
    py_eval : python_eval;
    COUNTER : UINT;
    _TMP_SEL15_OUT : UINT;
    _TMP_EQ13_OUT : BOOL;
    _TMP_ADD10_OUT : UINT;
    _TMP_AND7_OUT : BOOL;
  END_VAR

  _TMP_SEL15_OUT := SEL(_TMP_EQ13_OUT, _TMP_ADD10_OUT, 0);
  COUNTER := _TMP_SEL15_OUT;
  py_eval(TRIG := _TMP_AND7_OUT, CODE := CODE);
  ACK := py_eval.ACK;
  RESULT := py_eval.RESULT;
  _TMP_EQ13_OUT := EQ(N, _TMP_ADD10_OUT);
  _TMP_ADD10_OUT := ADD(COUNTER, 1);
  _TMP_AND7_OUT := AND(_TMP_EQ13_OUT, TRIG);
END_FUNCTION_BLOCK


FUNCTION AverageVal : REAL
  VAR_INPUT
    Cnt1 : INT;
    Cnt2 : INT;
    Cnt3 : INT;
    Cnt4 : INT;
    Cnt5 : INT;
  END_VAR
  VAR
    InputsNumber : REAL := 5.0;
  END_VAR

  AverageVal := INT_TO_REAL(Cnt1+Cnt2+Cnt3+Cnt4+Cnt5)/InputsNumber;
END_FUNCTION

FUNCTION_BLOCK CounterST
  VAR_INPUT
    Reset : BOOL;
  END_VAR
  VAR
    Cnt : INT;
  END_VAR
  VAR_OUTPUT
    OUT : INT;
  END_VAR
  VAR_EXTERNAL CONSTANT
    ResetCounterValue : INT;
  END_VAR

  IF Reset THEN
    Cnt := ResetCounterValue;
  ELSE
    Cnt := Cnt + 1;
  END_IF;

  Out := Cnt;
END_FUNCTION_BLOCK

FUNCTION_BLOCK CounterFBD
  VAR_INPUT
    Reset : BOOL;
  END_VAR
  VAR_OUTPUT
    OUT : INT;
  END_VAR
  VAR
    Cnt : INT;
  END_VAR
  VAR_EXTERNAL CONSTANT
    ResetCounterValue : INT;
  END_VAR
  VAR
    _TMP_SEL7_OUT : INT;
    _TMP_ADD4_OUT : INT;
  END_VAR

  _TMP_SEL7_OUT := SEL(Reset, _TMP_ADD4_OUT, ResetCounterValue);
  Cnt := _TMP_SEL7_OUT;
  OUT := Cnt;
  _TMP_ADD4_OUT := ADD(1, Cnt);
END_FUNCTION_BLOCK

FUNCTION_BLOCK CounterSFC
  VAR_INPUT
    Reset : BOOL;
  END_VAR
  VAR_OUTPUT
    OUT : INT;
  END_VAR
  VAR
    Cnt : INT;
  END_VAR
  VAR_EXTERNAL CONSTANT
    ResetCounterValue : INT;
  END_VAR

  INITIAL_STEP Start:
  END_STEP

  TRANSITION FROM Start TO ResetCounter
    := Reset;
  END_TRANSITION

  STEP ResetCounter:
    RESETCOUNTER_INLINE1(N);
    RESETCOUNTER_INLINE2(N);
  END_STEP

  ACTION RESETCOUNTER_INLINE1:
    Cnt := ResetCounterValue;
  END_ACTION

  ACTION RESETCOUNTER_INLINE2:
    OUT := Cnt;
  END_ACTION

  TRANSITION FROM ResetCounter TO Start
    := NOT Reset;
  END_TRANSITION

  TRANSITION FROM Start TO Count
    := NOT Reset;
  END_TRANSITION

  STEP Count:
    COUNT_INLINE3(N);
    COUNT_INLINE4(N);
  END_STEP

  ACTION COUNT_INLINE3:
    Cnt := Cnt + 1;
  END_ACTION

  ACTION COUNT_INLINE4:
    OUT := Cnt;
  END_ACTION

  TRANSITION FROM Count TO Start
    := Reset;
  END_TRANSITION

END_FUNCTION_BLOCK

FUNCTION_BLOCK CounterIL
  VAR
    Cnt : INT;
  END_VAR
  VAR_INPUT
    Reset : BOOL;
  END_VAR
  VAR_OUTPUT
    OUT : INT;
  END_VAR
  VAR_EXTERNAL CONSTANT
    ResetCounterValue : INT;
  END_VAR

  LD Reset
  JMPC ResetCnt

  (* increment counter *)
  LD Cnt
  ADD 1
  JMP QuitFb

  ResetCnt:
  (* reset counter *)
  LD ResetCounterValue

  QuitFb:
  (* save results *)
  ST Cnt
  ST Out
END_FUNCTION_BLOCK

FUNCTION_BLOCK CounterLD
  VAR_INPUT
    Reset : BOOL;
  END_VAR
  VAR_OUTPUT
    Out : INT;
  END_VAR
  VAR
    Cnt : INT;
  END_VAR
  VAR_EXTERNAL CONSTANT
    ResetCounterValue : INT;
  END_VAR
  VAR
    _TMP_SEL7_OUT : INT;
    _TMP_ADD4_OUT : INT;
  END_VAR

  _TMP_SEL7_OUT := SEL(Reset, _TMP_ADD4_OUT, ResetCounterValue);
  Cnt := _TMP_SEL7_OUT;
  Out := Cnt;
  _TMP_ADD4_OUT := ADD(1, Cnt);
END_FUNCTION_BLOCK

PROGRAM plc_prg
  VAR_INPUT
    Reset : BOOL;
  END_VAR
  VAR_OUTPUT
    Cnt1 : INT;
    Cnt2 : INT;
    Cnt3 : INT;
    Cnt4 : INT;
    Cnt5 : INT;
  END_VAR
  VAR
    CounterST0 : CounterST;
    CounterFBD0 : CounterFBD;
    CounterSFC0 : CounterSFC;
    CounterIL0 : CounterIL;
    CounterLD0 : CounterLD;
    AVCnt : REAL;
    _TMP_AverageVal17_OUT : REAL;
  END_VAR

  CounterST0(Reset := Reset);
  Cnt1 := CounterST0.OUT;
  _TMP_AverageVal17_OUT := AverageVal(Cnt1, Cnt2, Cnt3, Cnt4, Cnt5);
  AVCnt := _TMP_AverageVal17_OUT;
  CounterFBD0(Reset := Reset);
  Cnt2 := CounterFBD0.OUT;
  CounterSFC0(Reset := Reset);
  Cnt3 := CounterSFC0.OUT;
  CounterIL0(Reset := Reset);
  Cnt4 := CounterIL0.OUT;
  CounterLD0(Reset := Reset);
  Cnt5 := CounterLD0.Out;
END_PROGRAM


CONFIGURATION config
  VAR_GLOBAL CONSTANT
    ResetCounterValue : INT := 17;
  END_VAR

  RESOURCE resource1 ON PLC
    TASK plc_task(INTERVAL := T#100ms,PRIORITY := 1);
    PROGRAM plc_task_instance WITH plc_task : plc_prg;
  END_RESOURCE
END_CONFIGURATION
