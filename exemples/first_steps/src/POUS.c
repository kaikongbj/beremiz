#include "POUS.h"
// FUNCTION
BYTE BITS_BYTE(
  BOOL EN, 
  BOOL *__ENO, 
  BOOL BIT0, 
  BOOL BIT1, 
  BOOL BIT2, 
  BOOL BIT3, 
  BOOL BIT4, 
  BOOL BIT5, 
  BOOL BIT6, 
  BOOL BIT7)
{
  BOOL ENO = __BOOL_LITERAL(TRUE);
  BYTE BITS_BYTE = 0;

  // Control execution
  if (!EN) {
    if (__ENO != NULL) {
      *__ENO = __BOOL_LITERAL(FALSE);
    }
    return BITS_BYTE;
  }
  #define GetFbVar(var,...) __GET_VAR(data__->var,__VA_ARGS__)
  #define SetFbVar(var,val,...) __SET_VAR(data__->,var,__VA_ARGS__,val)

    BITS_BYTE|=(BIT0)?1:0;
    BITS_BYTE|=(BIT1)?2:0;
    BITS_BYTE|=(BIT2)?4:0;
    BITS_BYTE|=(BIT3)?8:0;
    BITS_BYTE|=(BIT4)?0x10:0;
    BITS_BYTE|=(BIT5)?0x20:0;
    BITS_BYTE|=(BIT6)?0x40:0;
    BITS_BYTE|=(BIT7)?0x80:0;

  #undef GetFbVar
  #undef SetFbVar
;
  goto __end;

  goto __end;

__end:
  if (__ENO != NULL) {
    *__ENO = ENO;
  }
  return BITS_BYTE;
}


// FUNCTION
WORD BITS_WORD(
  BOOL EN, 
  BOOL *__ENO, 
  BOOL BIT0, 
  BOOL BIT1, 
  BOOL BIT2, 
  BOOL BIT3, 
  BOOL BIT4, 
  BOOL BIT5, 
  BOOL BIT6, 
  BOOL BIT7, 
  BOOL BIT8, 
  BOOL BIT9, 
  BOOL BIT10, 
  BOOL BIT11, 
  BOOL BIT12, 
  BOOL BIT13, 
  BOOL BIT14, 
  BOOL BIT15)
{
  BOOL ENO = __BOOL_LITERAL(TRUE);
  WORD BITS_WORD = 0;

  // Control execution
  if (!EN) {
    if (__ENO != NULL) {
      *__ENO = __BOOL_LITERAL(FALSE);
    }
    return BITS_WORD;
  }
  #define GetFbVar(var,...) __GET_VAR(data__->var,__VA_ARGS__)
  #define SetFbVar(var,val,...) __SET_VAR(data__->,var,__VA_ARGS__,val)

    BITS_WORD|=(BIT0)?1:0;
    BITS_WORD|=(BIT1)?2:0;
    BITS_WORD|=(BIT2)?4:0;
    BITS_WORD|=(BIT3)?8:0;
    BITS_WORD|=(BIT4)?0x10:0;
    BITS_WORD|=(BIT5)?0x20:0;
    BITS_WORD|=(BIT6)?0x40:0;
    BITS_WORD|=(BIT7)?0x80:0;
    BITS_WORD|=(BIT8)?0x100:0;
    BITS_WORD|=(BIT9)?0x200:0;
    BITS_WORD|=(BIT10)?0x400:0;
    BITS_WORD|=(BIT11)?0x800:0;
    BITS_WORD|=(BIT12)?0x1000:0;
    BITS_WORD|=(BIT13)?0x2000:0;
    BITS_WORD|=(BIT14)?0x4000:0;
    BITS_WORD|=(BIT15)?0x8000:0;

  #undef GetFbVar
  #undef SetFbVar
;
  goto __end;

  goto __end;

__end:
  if (__ENO != NULL) {
    *__ENO = ENO;
  }
  return BITS_WORD;
}


// FUNCTION
UDINT TIMESTAMP(
  BOOL EN, 
  BOOL *__ENO, 
  BOOL USERTC)
{
  BOOL ENO = __BOOL_LITERAL(TRUE);
  UDINT TIMESTAMP = 0;

  // Control execution
  if (!EN) {
    if (__ENO != NULL) {
      *__ENO = __BOOL_LITERAL(FALSE);
    }
    return TIMESTAMP;
  }
  #define GetFbVar(var,...) __GET_VAR(data__->var,__VA_ARGS__)
  #define SetFbVar(var,val,...) __SET_VAR(data__->,var,__VA_ARGS__,val)

    TIMESTAMP=plc_rte->timestamp();
    
  #undef GetFbVar
  #undef SetFbVar
;
  goto __end;

  goto __end;

__end:
  if (__ENO != NULL) {
    *__ENO = ENO;
  }
  return TIMESTAMP;
}


void LOGGER_init__(LOGGER *data__, BOOL retain) {
  __INIT_VAR(data__->EN,__BOOL_LITERAL(TRUE),retain)
  __INIT_VAR(data__->ENO,__BOOL_LITERAL(TRUE),retain)
  __INIT_VAR(data__->TRIG,__BOOL_LITERAL(FALSE),retain)
  __INIT_VAR(data__->MSG,__STRING_LITERAL(0,""),retain)
  __INIT_VAR(data__->LEVEL,LOGLEVEL__INFO,retain)
  __INIT_VAR(data__->TRIG0,__BOOL_LITERAL(FALSE),retain)
}

// Code part
void LOGGER_body__(LOGGER *data__) {
  // Control execution
  if (!__GET_VAR(data__->EN)) {
    __SET_VAR(data__->,ENO,,__BOOL_LITERAL(FALSE));
    return;
  }
  else {
    __SET_VAR(data__->,ENO,,__BOOL_LITERAL(TRUE));
  }
  // Initialise TEMP variables @generate_c.cc L1201

  if ((__GET_VAR(data__->TRIG,) && !(__GET_VAR(data__->TRIG0,)))) {
    #define GetFbVar(var,...) __GET_VAR(data__->var,__VA_ARGS__)
    #define SetFbVar(var,val,...) __SET_VAR(data__->,var,__VA_ARGS__,val)

   LogMessage(GetFbVar(LEVEL),(char*)GetFbVar(MSG, .body),GetFbVar(MSG, .len));
  
    #undef GetFbVar
    #undef SetFbVar
;
  };
  __SET_VAR(data__->,TRIG0,,__GET_VAR(data__->TRIG,));

  goto __end;

__end:
  return;
} // LOGGER_body__() 





void ETHERLABSDOUPLOAD_init__(ETHERLABSDOUPLOAD *data__, BOOL retain) {
  __INIT_VAR(data__->EN,__BOOL_LITERAL(TRUE),retain)
  __INIT_VAR(data__->ENO,__BOOL_LITERAL(TRUE),retain)
  __INIT_VAR(data__->EXECUTE,__BOOL_LITERAL(FALSE),retain)
  __INIT_VAR(data__->POS,0,retain)
  __INIT_VAR(data__->INDEX,0,retain)
  __INIT_VAR(data__->SUBINDEX,0,retain)
  __INIT_VAR(data__->VARSIZE,0,retain)
  __INIT_VAR(data__->ACK,__BOOL_LITERAL(FALSE),retain)
  __INIT_VAR(data__->VALID,__BOOL_LITERAL(FALSE),retain)
  __INIT_VAR(data__->VALUE,__STRING_LITERAL(0,""),retain)
  __INIT_VAR(data__->EXECUTE0,__BOOL_LITERAL(FALSE),retain)
  __INIT_VAR(data__->STATE,0,retain)
}

// Code part
void ETHERLABSDOUPLOAD_body__(ETHERLABSDOUPLOAD *data__) {
  // Control execution
  if (!__GET_VAR(data__->EN)) {
    __SET_VAR(data__->,ENO,,__BOOL_LITERAL(FALSE));
    return;
  }
  else {
    __SET_VAR(data__->,ENO,,__BOOL_LITERAL(TRUE));
  }
  // Initialise TEMP variables @generate_c.cc L1201

  #define GetFbVar(var,...) __GET_VAR(data__->var,__VA_ARGS__)
  #define SetFbVar(var,val,...) __SET_VAR(data__->,var,__VA_ARGS__,val)
extern int AcquireSDOLock();
  #undef GetFbVar
  #undef SetFbVar
;
  #define GetFbVar(var,...) __GET_VAR(data__->var,__VA_ARGS__)
  #define SetFbVar(var,val,...) __SET_VAR(data__->,var,__VA_ARGS__,val)
extern int HasAnswer();
  #undef GetFbVar
  #undef SetFbVar
;
  #define GetFbVar(var,...) __GET_VAR(data__->var,__VA_ARGS__)
  #define SetFbVar(var,val,...) __SET_VAR(data__->,var,__VA_ARGS__,val)
extern void ReleaseSDOLock();
  #undef GetFbVar
  #undef SetFbVar
;
  {
    INT __case_expression = __GET_VAR(data__->STATE,);
    if ((__case_expression == 0)) {
      if ((__GET_VAR(data__->EXECUTE,) && !(__GET_VAR(data__->EXECUTE0,)))) {
        __SET_VAR(data__->,STATE,,1);
        __SET_VAR(data__->,ACK,,0);
        __SET_VAR(data__->,VALID,,0);
        __SET_VAR(data__->,VALUE,,__STRING_LITERAL(4,"None"));
      };
    }
    else if ((__case_expression == 1)) {
      #define GetFbVar(var,...) __GET_VAR(data__->var,__VA_ARGS__)
      #define SetFbVar(var,val,...) __SET_VAR(data__->,var,__VA_ARGS__,val)
if (AcquireSDOLock()) __SET_VAR(data__->,STATE,, 2)
      #undef GetFbVar
      #undef SetFbVar
;
    }
    else if ((__case_expression == 2)) {
      #define GetFbVar(var,...) __GET_VAR(data__->var,__VA_ARGS__)
      #define SetFbVar(var,val,...) __SET_VAR(data__->,var,__VA_ARGS__,val)

    int res=plc_rte->soem->SDOUpload(GetFbVar(POS), GetFbVar(INDEX), GetFbVar(SUBINDEX), GetFbVar(VARSIZE),GetFbVar(VALUE).body);
    if(res<0){
    __SET_VAR(data__->,VALID,, 0);
    }
    else{
    __SET_VAR(data__->,VALID,, 1);
    }
    
      #undef GetFbVar
      #undef SetFbVar
;
      __SET_VAR(data__->,STATE,,3);
    }
    else if ((__case_expression == 3)) {
      #define GetFbVar(var,...) __GET_VAR(data__->var,__VA_ARGS__)
      #define SetFbVar(var,val,...) __SET_VAR(data__->,var,__VA_ARGS__,val)
if (HasAnswer()) __SET_VAR(data__->,STATE,, 4)
      #undef GetFbVar
      #undef SetFbVar
;
    }
    else if ((__case_expression == 4)) {
      __SET_VAR(data__->,ACK,,1);
      __SET_VAR(data__->,STATE,,0);
      #define GetFbVar(var,...) __GET_VAR(data__->var,__VA_ARGS__)
      #define SetFbVar(var,val,...) __SET_VAR(data__->,var,__VA_ARGS__,val)
ReleaseSDOLock();
      #undef GetFbVar
      #undef SetFbVar
;
    }
    else {
      __SET_VAR(data__->,STATE,,0);
    }
  };
  __SET_VAR(data__->,EXECUTE0,,__GET_VAR(data__->EXECUTE,));

  goto __end;

__end:
  return;
} // ETHERLABSDOUPLOAD_body__() 





void ETHERLABSDODOWNLOAD_init__(ETHERLABSDODOWNLOAD *data__, BOOL retain) {
  __INIT_VAR(data__->EN,__BOOL_LITERAL(TRUE),retain)
  __INIT_VAR(data__->ENO,__BOOL_LITERAL(TRUE),retain)
  __INIT_VAR(data__->EXECUTE,__BOOL_LITERAL(FALSE),retain)
  __INIT_VAR(data__->POS,0,retain)
  __INIT_VAR(data__->INDEX,0,retain)
  __INIT_VAR(data__->SUBINDEX,0,retain)
  __INIT_VAR(data__->VARSIZE,0,retain)
  __INIT_VAR(data__->VALUE,__STRING_LITERAL(0,""),retain)
  __INIT_VAR(data__->ACK,__BOOL_LITERAL(FALSE),retain)
  __INIT_VAR(data__->ERROR,__BOOL_LITERAL(FALSE),retain)
  __INIT_VAR(data__->EXECUTE0,__BOOL_LITERAL(FALSE),retain)
  __INIT_VAR(data__->STATE,0,retain)
}

// Code part
void ETHERLABSDODOWNLOAD_body__(ETHERLABSDODOWNLOAD *data__) {
  // Control execution
  if (!__GET_VAR(data__->EN)) {
    __SET_VAR(data__->,ENO,,__BOOL_LITERAL(FALSE));
    return;
  }
  else {
    __SET_VAR(data__->,ENO,,__BOOL_LITERAL(TRUE));
  }
  // Initialise TEMP variables @generate_c.cc L1201

  #define GetFbVar(var,...) __GET_VAR(data__->var,__VA_ARGS__)
  #define SetFbVar(var,val,...) __SET_VAR(data__->,var,__VA_ARGS__,val)
extern int AcquireSDOLock();
  #undef GetFbVar
  #undef SetFbVar
;
  #define GetFbVar(var,...) __GET_VAR(data__->var,__VA_ARGS__)
  #define SetFbVar(var,val,...) __SET_VAR(data__->,var,__VA_ARGS__,val)
extern int HasAnswer();
  #undef GetFbVar
  #undef SetFbVar
;
  #define GetFbVar(var,...) __GET_VAR(data__->var,__VA_ARGS__)
  #define SetFbVar(var,val,...) __SET_VAR(data__->,var,__VA_ARGS__,val)
extern void ReleaseSDOLock();
  #undef GetFbVar
  #undef SetFbVar
;
  {
    INT __case_expression = __GET_VAR(data__->STATE,);
    if ((__case_expression == 0)) {
      if ((__GET_VAR(data__->EXECUTE,) && !(__GET_VAR(data__->EXECUTE0,)))) {
        __SET_VAR(data__->,STATE,,1);
        __SET_VAR(data__->,ACK,,0);
        __SET_VAR(data__->,ERROR,,0);
      };
    }
    else if ((__case_expression == 1)) {
      #define GetFbVar(var,...) __GET_VAR(data__->var,__VA_ARGS__)
      #define SetFbVar(var,val,...) __SET_VAR(data__->,var,__VA_ARGS__,val)
if (AcquireSDOLock()) __SET_VAR(data__->,STATE,, 2)
      #undef GetFbVar
      #undef SetFbVar
;
    }
    else if ((__case_expression == 2)) {
      #define GetFbVar(var,...) __GET_VAR(data__->var,__VA_ARGS__)
      #define SetFbVar(var,val,...) __SET_VAR(data__->,var,__VA_ARGS__,val)

    int res=plc_rte->soem->SDODownload(GetFbVar(POS), GetFbVar(INDEX), GetFbVar(SUBINDEX), GetFbVar(VARSIZE), GetFbVar(VALUE).body);
    if(res<0){
    __SET_VAR(data__->,ERROR,, 1);
    }
    else{
     __SET_VAR(data__->,ERROR,, 0);
    }
    
      #undef GetFbVar
      #undef SetFbVar
;
      __SET_VAR(data__->,STATE,,3);
    }
    else if ((__case_expression == 3)) {
      #define GetFbVar(var,...) __GET_VAR(data__->var,__VA_ARGS__)
      #define SetFbVar(var,val,...) __SET_VAR(data__->,var,__VA_ARGS__,val)
if (HasAnswer()) __SET_VAR(data__->,STATE,, 4)
      #undef GetFbVar
      #undef SetFbVar
;
    }
    else if ((__case_expression == 4)) {
      __SET_VAR(data__->,ACK,,1);
      __SET_VAR(data__->,STATE,,0);
      #define GetFbVar(var,...) __GET_VAR(data__->var,__VA_ARGS__)
      #define SetFbVar(var,val,...) __SET_VAR(data__->,var,__VA_ARGS__,val)
ReleaseSDOLock();
      #undef GetFbVar
      #undef SetFbVar
;
    }
    else {
      __SET_VAR(data__->,STATE,,0);
    }
  };
  __SET_VAR(data__->,EXECUTE0,,__GET_VAR(data__->EXECUTE,));

  goto __end;

__end:
  return;
} // ETHERLABSDODOWNLOAD_body__() 





void ETHERLABSETTORQUELIMIT_init__(ETHERLABSETTORQUELIMIT *data__, BOOL retain) {
  __INIT_VAR(data__->EN,__BOOL_LITERAL(TRUE),retain)
  __INIT_VAR(data__->ENO,__BOOL_LITERAL(TRUE),retain)
  __INIT_VAR(data__->POS,0,retain)
  __INIT_VAR(data__->EXECUTE,__BOOL_LITERAL(FALSE),retain)
  __INIT_VAR(data__->TORQUELIMITPOS,0,retain)
  __INIT_VAR(data__->TORQUELIMITNEG,0,retain)
  __INIT_VAR(data__->DONE,__BOOL_LITERAL(FALSE),retain)
  __INIT_VAR(data__->BUSY,__BOOL_LITERAL(FALSE),retain)
  __INIT_VAR(data__->ERROR,__BOOL_LITERAL(FALSE),retain)
  __INIT_VAR(data__->ERRORID,0,retain)
  ETHERLABSDODOWNLOAD_init__(&data__->ETHERLABSDOUPLOAD0,retain);
  ETHERLABSDODOWNLOAD_init__(&data__->ETHERLABSDOUPLOAD1,retain);
  RS_init__(&data__->RS0,retain);
  __INIT_VAR(data__->_TMP_AND16_OUT,__BOOL_LITERAL(FALSE),retain)
  __INIT_VAR(data__->_TMP_AND19_OUT,__BOOL_LITERAL(FALSE),retain)
  __INIT_VAR(data__->_TMP_UINT_TO_STRING25_OUT,__STRING_LITERAL(0,""),retain)
  __INIT_VAR(data__->_TMP_OR18_OUT,__BOOL_LITERAL(FALSE),retain)
  __INIT_VAR(data__->_TMP_UINT_TO_STRING12_OUT,__STRING_LITERAL(0,""),retain)
}

// Code part
void ETHERLABSETTORQUELIMIT_body__(ETHERLABSETTORQUELIMIT *data__) {
  // Control execution
  if (!__GET_VAR(data__->EN)) {
    __SET_VAR(data__->,ENO,,__BOOL_LITERAL(FALSE));
    return;
  }
  else {
    __SET_VAR(data__->,ENO,,__BOOL_LITERAL(TRUE));
  }
  // Initialise TEMP variables @generate_c.cc L1201

  __SET_VAR(data__->,_TMP_AND16_OUT,,AND__BOOL__BOOL(
    (BOOL)__BOOL_LITERAL(TRUE),
    NULL,
    (UINT)2,
    (BOOL)__GET_VAR(data__->ETHERLABSDOUPLOAD0.ACK,),
    (BOOL)__GET_VAR(data__->ETHERLABSDOUPLOAD1.ACK,)));
  __SET_VAR(data__->,DONE,,__GET_VAR(data__->_TMP_AND16_OUT,));
  __SET_VAR(data__->,_TMP_AND19_OUT,,AND__BOOL__BOOL(
    (BOOL)__BOOL_LITERAL(TRUE),
    NULL,
    (UINT)2,
    (BOOL)__GET_VAR(data__->_TMP_AND16_OUT,),
    (BOOL)__GET_VAR(data__->_TMP_OR18_OUT,)));
  __SET_VAR(data__->,ERROR,,__GET_VAR(data__->_TMP_AND19_OUT,));
  __SET_VAR(data__->RS0.,S,,__GET_VAR(data__->EXECUTE,));
  __SET_VAR(data__->RS0.,R1,,__GET_VAR(data__->DONE,));
  RS_body__(&data__->RS0);
  __SET_VAR(data__->,BUSY,,__GET_VAR(data__->RS0.Q1,));
  __SET_VAR(data__->ETHERLABSDOUPLOAD0.,EXECUTE,,__GET_VAR(data__->EXECUTE,));
  __SET_VAR(data__->ETHERLABSDOUPLOAD0.,POS,,__GET_VAR(data__->POS,));
  __SET_VAR(data__->ETHERLABSDOUPLOAD0.,INDEX,,0x60E0);
  __SET_VAR(data__->ETHERLABSDOUPLOAD0.,SUBINDEX,,0);
  __SET_VAR(data__->ETHERLABSDOUPLOAD0.,VALUE,,__GET_VAR(data__->_TMP_UINT_TO_STRING25_OUT,));
  ETHERLABSDODOWNLOAD_body__(&data__->ETHERLABSDOUPLOAD0);
  __SET_VAR(data__->,_TMP_UINT_TO_STRING25_OUT,,UINT_TO_STRING(
    (BOOL)__BOOL_LITERAL(TRUE),
    NULL,
    (UINT)__GET_VAR(data__->TORQUELIMITPOS,)));
  __SET_VAR(data__->,_TMP_OR18_OUT,,OR__BOOL__BOOL(
    (BOOL)__BOOL_LITERAL(TRUE),
    NULL,
    (UINT)2,
    (BOOL)__GET_VAR(data__->ETHERLABSDOUPLOAD0.ERROR,),
    (BOOL)__GET_VAR(data__->ETHERLABSDOUPLOAD1.ERROR,)));
  __SET_VAR(data__->ETHERLABSDOUPLOAD1.,EXECUTE,,__GET_VAR(data__->EXECUTE,));
  __SET_VAR(data__->ETHERLABSDOUPLOAD1.,POS,,__GET_VAR(data__->POS,));
  __SET_VAR(data__->ETHERLABSDOUPLOAD1.,INDEX,,0x60E1);
  __SET_VAR(data__->ETHERLABSDOUPLOAD1.,SUBINDEX,,0);
  __SET_VAR(data__->ETHERLABSDOUPLOAD1.,VALUE,,__GET_VAR(data__->_TMP_UINT_TO_STRING12_OUT,));
  ETHERLABSDODOWNLOAD_body__(&data__->ETHERLABSDOUPLOAD1);
  __SET_VAR(data__->,_TMP_UINT_TO_STRING12_OUT,,UINT_TO_STRING(
    (BOOL)__BOOL_LITERAL(TRUE),
    NULL,
    (UINT)__GET_VAR(data__->TORQUELIMITNEG,)));

  goto __end;

__end:
  return;
} // ETHERLABSETTORQUELIMIT_body__() 





void ETHERLABGETTORQUELIMIT_init__(ETHERLABGETTORQUELIMIT *data__, BOOL retain) {
  __INIT_VAR(data__->EN,__BOOL_LITERAL(TRUE),retain)
  __INIT_VAR(data__->ENO,__BOOL_LITERAL(TRUE),retain)
  __INIT_VAR(data__->POS,0,retain)
  __INIT_VAR(data__->EXECUTE,__BOOL_LITERAL(FALSE),retain)
  __INIT_VAR(data__->DONE,__BOOL_LITERAL(FALSE),retain)
  __INIT_VAR(data__->BUSY,__BOOL_LITERAL(FALSE),retain)
  __INIT_VAR(data__->ERROR,__BOOL_LITERAL(FALSE),retain)
  __INIT_VAR(data__->ERRORID,0,retain)
  __INIT_VAR(data__->TORQUELIMITPOS,0,retain)
  __INIT_VAR(data__->TORQUELIMITNEG,0,retain)
  ETHERLABSDOUPLOAD_init__(&data__->ETHERLABSDOUPLOAD0,retain);
  ETHERLABSDOUPLOAD_init__(&data__->ETHERLABSDOUPLOAD1,retain);
  RS_init__(&data__->RS0,retain);
  __INIT_VAR(data__->_TMP_AND16_OUT,__BOOL_LITERAL(FALSE),retain)
  __INIT_VAR(data__->_TMP_STRING_TO_UINT12_OUT,0,retain)
  __INIT_VAR(data__->_TMP_AND19_OUT,__BOOL_LITERAL(FALSE),retain)
  __INIT_VAR(data__->_TMP_STRING_TO_UINT13_OUT,0,retain)
  __INIT_VAR(data__->_TMP_OR18_OUT,__BOOL_LITERAL(FALSE),retain)
}

// Code part
void ETHERLABGETTORQUELIMIT_body__(ETHERLABGETTORQUELIMIT *data__) {
  // Control execution
  if (!__GET_VAR(data__->EN)) {
    __SET_VAR(data__->,ENO,,__BOOL_LITERAL(FALSE));
    return;
  }
  else {
    __SET_VAR(data__->,ENO,,__BOOL_LITERAL(TRUE));
  }
  // Initialise TEMP variables @generate_c.cc L1201

  __SET_VAR(data__->,_TMP_AND16_OUT,,AND__BOOL__BOOL(
    (BOOL)__BOOL_LITERAL(TRUE),
    NULL,
    (UINT)2,
    (BOOL)__GET_VAR(data__->ETHERLABSDOUPLOAD0.ACK,),
    (BOOL)__GET_VAR(data__->ETHERLABSDOUPLOAD1.ACK,)));
  __SET_VAR(data__->,DONE,,__GET_VAR(data__->_TMP_AND16_OUT,));
  __SET_VAR(data__->,_TMP_STRING_TO_UINT12_OUT,,STRING_TO_UINT(
    (BOOL)__BOOL_LITERAL(TRUE),
    NULL,
    (STRING)__GET_VAR(data__->ETHERLABSDOUPLOAD0.VALUE,)));
  __SET_VAR(data__->,TORQUELIMITPOS,,__GET_VAR(data__->_TMP_STRING_TO_UINT12_OUT,));
  __SET_VAR(data__->,_TMP_AND19_OUT,,AND__BOOL__BOOL(
    (BOOL)__BOOL_LITERAL(TRUE),
    NULL,
    (UINT)2,
    (BOOL)__GET_VAR(data__->_TMP_AND16_OUT,),
    (BOOL)__GET_VAR(data__->_TMP_OR18_OUT,)));
  __SET_VAR(data__->,ERROR,,__GET_VAR(data__->_TMP_AND19_OUT,));
  __SET_VAR(data__->,_TMP_STRING_TO_UINT13_OUT,,STRING_TO_UINT(
    (BOOL)__BOOL_LITERAL(TRUE),
    NULL,
    (STRING)__GET_VAR(data__->ETHERLABSDOUPLOAD1.VALUE,)));
  __SET_VAR(data__->,TORQUELIMITNEG,,__GET_VAR(data__->_TMP_STRING_TO_UINT13_OUT,));
  __SET_VAR(data__->RS0.,S,,__GET_VAR(data__->EXECUTE,));
  __SET_VAR(data__->RS0.,R1,,__GET_VAR(data__->DONE,));
  RS_body__(&data__->RS0);
  __SET_VAR(data__->,BUSY,,__GET_VAR(data__->RS0.Q1,));
  __SET_VAR(data__->ETHERLABSDOUPLOAD0.,EXECUTE,,__GET_VAR(data__->EXECUTE,));
  __SET_VAR(data__->ETHERLABSDOUPLOAD0.,POS,,__GET_VAR(data__->POS,));
  __SET_VAR(data__->ETHERLABSDOUPLOAD0.,INDEX,,0x60E0);
  __SET_VAR(data__->ETHERLABSDOUPLOAD0.,SUBINDEX,,0);
  ETHERLABSDOUPLOAD_body__(&data__->ETHERLABSDOUPLOAD0);
  __SET_VAR(data__->,_TMP_OR18_OUT,,OR__BOOL__BOOL(
    (BOOL)__BOOL_LITERAL(TRUE),
    NULL,
    (UINT)2,
    (BOOL)!(__GET_VAR(data__->ETHERLABSDOUPLOAD0.VALID,)),
    (BOOL)!(__GET_VAR(data__->ETHERLABSDOUPLOAD1.VALID,))));
  __SET_VAR(data__->ETHERLABSDOUPLOAD1.,EXECUTE,,__GET_VAR(data__->EXECUTE,));
  __SET_VAR(data__->ETHERLABSDOUPLOAD1.,POS,,__GET_VAR(data__->POS,));
  __SET_VAR(data__->ETHERLABSDOUPLOAD1.,INDEX,,0x60E1);
  __SET_VAR(data__->ETHERLABSDOUPLOAD1.,SUBINDEX,,0);
  ETHERLABSDOUPLOAD_body__(&data__->ETHERLABSDOUPLOAD1);

  goto __end;

__end:
  return;
} // ETHERLABGETTORQUELIMIT_body__() 





void PYTHON_EVAL_init__(PYTHON_EVAL *data__, BOOL retain) {
  __INIT_VAR(data__->EN,__BOOL_LITERAL(TRUE),retain)
  __INIT_VAR(data__->ENO,__BOOL_LITERAL(TRUE),retain)
  __INIT_VAR(data__->TRIG,__BOOL_LITERAL(FALSE),retain)
  __INIT_VAR(data__->CODE,__STRING_LITERAL(0,""),retain)
  __INIT_VAR(data__->ACK,__BOOL_LITERAL(FALSE),retain)
  __INIT_VAR(data__->RESULT,__STRING_LITERAL(0,""),retain)
  __INIT_VAR(data__->STATE,0,retain)
  __INIT_VAR(data__->BUFFER,__STRING_LITERAL(0,""),retain)
  __INIT_VAR(data__->PREBUFFER,__STRING_LITERAL(0,""),retain)
  __INIT_VAR(data__->TRIGM1,__BOOL_LITERAL(FALSE),retain)
  __INIT_VAR(data__->TRIGGED,__BOOL_LITERAL(FALSE),retain)
}

// Code part
void PYTHON_EVAL_body__(PYTHON_EVAL *data__) {
  // Control execution
  if (!__GET_VAR(data__->EN)) {
    __SET_VAR(data__->,ENO,,__BOOL_LITERAL(FALSE));
    return;
  }
  else {
    __SET_VAR(data__->,ENO,,__BOOL_LITERAL(TRUE));
  }
  // Initialise TEMP variables @generate_c.cc L1201

  __IL_DEFVAR_T __IL_DEFVAR;
  __IL_DEFVAR_T __IL_DEFVAR_BACK;
  #define GetFbVar(var,...) __GET_VAR(data__->var,__VA_ARGS__)
  #define SetFbVar(var,val,...) __SET_VAR(data__->,var,__VA_ARGS__,val)
extern void __PythonEvalFB(int, PYTHON_EVAL*);__PythonEvalFB(0, data__);
  #undef GetFbVar
  #undef SetFbVar
;

  goto __end;

__end:
  return;
} // PYTHON_EVAL_body__() 





void PYTHON_POLL_init__(PYTHON_POLL *data__, BOOL retain) {
  __INIT_VAR(data__->EN,__BOOL_LITERAL(TRUE),retain)
  __INIT_VAR(data__->ENO,__BOOL_LITERAL(TRUE),retain)
  __INIT_VAR(data__->TRIG,__BOOL_LITERAL(FALSE),retain)
  __INIT_VAR(data__->CODE,__STRING_LITERAL(0,""),retain)
  __INIT_VAR(data__->ACK,__BOOL_LITERAL(FALSE),retain)
  __INIT_VAR(data__->RESULT,__STRING_LITERAL(0,""),retain)
  __INIT_VAR(data__->STATE,0,retain)
  __INIT_VAR(data__->BUFFER,__STRING_LITERAL(0,""),retain)
  __INIT_VAR(data__->PREBUFFER,__STRING_LITERAL(0,""),retain)
  __INIT_VAR(data__->TRIGM1,__BOOL_LITERAL(FALSE),retain)
  __INIT_VAR(data__->TRIGGED,__BOOL_LITERAL(FALSE),retain)
}

// Code part
void PYTHON_POLL_body__(PYTHON_POLL *data__) {
  // Control execution
  if (!__GET_VAR(data__->EN)) {
    __SET_VAR(data__->,ENO,,__BOOL_LITERAL(FALSE));
    return;
  }
  else {
    __SET_VAR(data__->,ENO,,__BOOL_LITERAL(TRUE));
  }
  // Initialise TEMP variables @generate_c.cc L1201

  __IL_DEFVAR_T __IL_DEFVAR;
  __IL_DEFVAR_T __IL_DEFVAR_BACK;
  #define GetFbVar(var,...) __GET_VAR(data__->var,__VA_ARGS__)
  #define SetFbVar(var,val,...) __SET_VAR(data__->,var,__VA_ARGS__,val)
extern void __PythonEvalFB(int, PYTHON_EVAL*);__PythonEvalFB(1,(PYTHON_EVAL*)(void*)data__);
  #undef GetFbVar
  #undef SetFbVar
;

  goto __end;

__end:
  return;
} // PYTHON_POLL_body__() 





void PYTHON_GEAR_init__(PYTHON_GEAR *data__, BOOL retain) {
  __INIT_VAR(data__->EN,__BOOL_LITERAL(TRUE),retain)
  __INIT_VAR(data__->ENO,__BOOL_LITERAL(TRUE),retain)
  __INIT_VAR(data__->N,0,retain)
  __INIT_VAR(data__->TRIG,__BOOL_LITERAL(FALSE),retain)
  __INIT_VAR(data__->CODE,__STRING_LITERAL(0,""),retain)
  __INIT_VAR(data__->ACK,__BOOL_LITERAL(FALSE),retain)
  __INIT_VAR(data__->RESULT,__STRING_LITERAL(0,""),retain)
  PYTHON_EVAL_init__(&data__->PY_EVAL,retain);
  __INIT_VAR(data__->COUNTER,0,retain)
  __INIT_VAR(data__->_TMP_SEL15_OUT,0,retain)
  __INIT_VAR(data__->_TMP_EQ13_OUT,__BOOL_LITERAL(FALSE),retain)
  __INIT_VAR(data__->_TMP_ADD10_OUT,0,retain)
  __INIT_VAR(data__->_TMP_AND7_OUT,__BOOL_LITERAL(FALSE),retain)
}

// Code part
void PYTHON_GEAR_body__(PYTHON_GEAR *data__) {
  // Control execution
  if (!__GET_VAR(data__->EN)) {
    __SET_VAR(data__->,ENO,,__BOOL_LITERAL(FALSE));
    return;
  }
  else {
    __SET_VAR(data__->,ENO,,__BOOL_LITERAL(TRUE));
  }
  // Initialise TEMP variables @generate_c.cc L1201

  __SET_VAR(data__->,_TMP_SEL15_OUT,,SEL__UINT__BOOL__UINT__UINT(
    (BOOL)__BOOL_LITERAL(TRUE),
    NULL,
    (BOOL)__GET_VAR(data__->_TMP_EQ13_OUT,),
    (UINT)__GET_VAR(data__->_TMP_ADD10_OUT,),
    (UINT)0));
  __SET_VAR(data__->,COUNTER,,__GET_VAR(data__->_TMP_SEL15_OUT,));
  __SET_VAR(data__->PY_EVAL.,TRIG,,__GET_VAR(data__->_TMP_AND7_OUT,));
  __SET_VAR(data__->PY_EVAL.,CODE,,__GET_VAR(data__->CODE,));
  PYTHON_EVAL_body__(&data__->PY_EVAL);
  __SET_VAR(data__->,ACK,,__GET_VAR(data__->PY_EVAL.ACK,));
  __SET_VAR(data__->,RESULT,,__GET_VAR(data__->PY_EVAL.RESULT,));
  __SET_VAR(data__->,_TMP_EQ13_OUT,,EQ__BOOL__UINT(
    (BOOL)__BOOL_LITERAL(TRUE),
    NULL,
    (UINT)2,
    (UINT)__GET_VAR(data__->N,),
    (UINT)__GET_VAR(data__->_TMP_ADD10_OUT,)));
  __SET_VAR(data__->,_TMP_ADD10_OUT,,ADD__UINT__UINT(
    (BOOL)__BOOL_LITERAL(TRUE),
    NULL,
    (UINT)2,
    (UINT)__GET_VAR(data__->COUNTER,),
    (UINT)1));
  __SET_VAR(data__->,_TMP_AND7_OUT,,AND__BOOL__BOOL(
    (BOOL)__BOOL_LITERAL(TRUE),
    NULL,
    (UINT)2,
    (BOOL)__GET_VAR(data__->_TMP_EQ13_OUT,),
    (BOOL)__GET_VAR(data__->TRIG,)));

  goto __end;

__end:
  return;
} // PYTHON_GEAR_body__() 





// FUNCTION
REAL AVERAGEVAL(
  BOOL EN, 
  BOOL *__ENO, 
  INT CNT1, 
  INT CNT2, 
  INT CNT3, 
  INT CNT4, 
  INT CNT5)
{
  BOOL ENO = __BOOL_LITERAL(TRUE);
  REAL INPUTSNUMBER = 5.0;
  REAL AVERAGEVAL = 0;

  // Control execution
  if (!EN) {
    if (__ENO != NULL) {
      *__ENO = __BOOL_LITERAL(FALSE);
    }
    return AVERAGEVAL;
  }
  AVERAGEVAL = (INT_TO_REAL(
    (BOOL)__BOOL_LITERAL(TRUE),
    NULL,
    (INT)((((CNT1 + CNT2) + CNT3) + CNT4) + CNT5)) / INPUTSNUMBER);

  goto __end;

__end:
  if (__ENO != NULL) {
    *__ENO = ENO;
  }
  return AVERAGEVAL;
}


void COUNTERST_init__(COUNTERST *data__, BOOL retain) {
  __INIT_VAR(data__->EN,__BOOL_LITERAL(TRUE),retain)
  __INIT_VAR(data__->ENO,__BOOL_LITERAL(TRUE),retain)
  __INIT_VAR(data__->RESET,__BOOL_LITERAL(FALSE),retain)
  __INIT_VAR(data__->CNT,0,retain)
  __INIT_VAR(data__->OUT,0,retain)
  __INIT_EXTERNAL(INT,RESETCOUNTERVALUE,data__->RESETCOUNTERVALUE,retain)
}

// Code part
void COUNTERST_body__(COUNTERST *data__) {
  // Control execution
  if (!__GET_VAR(data__->EN)) {
    __SET_VAR(data__->,ENO,,__BOOL_LITERAL(FALSE));
    return;
  }
  else {
    __SET_VAR(data__->,ENO,,__BOOL_LITERAL(TRUE));
  }
  // Initialise TEMP variables @generate_c.cc L1201

  if (__GET_VAR(data__->RESET,)) {
    __SET_VAR(data__->,CNT,,__GET_EXTERNAL(RESETCOUNTERVALUE,));
  } else {
    __SET_VAR(data__->,CNT,,(__GET_VAR(data__->CNT,) + 1));
  };
  __SET_VAR(data__->,OUT,,__GET_VAR(data__->CNT,));

  goto __end;

__end:
  return;
} // COUNTERST_body__() 





void COUNTERFBD_init__(COUNTERFBD *data__, BOOL retain) {
  __INIT_VAR(data__->EN,__BOOL_LITERAL(TRUE),retain)
  __INIT_VAR(data__->ENO,__BOOL_LITERAL(TRUE),retain)
  __INIT_VAR(data__->RESET,__BOOL_LITERAL(FALSE),retain)
  __INIT_VAR(data__->OUT,0,retain)
  __INIT_VAR(data__->CNT,0,retain)
  __INIT_EXTERNAL(INT,RESETCOUNTERVALUE,data__->RESETCOUNTERVALUE,retain)
  __INIT_VAR(data__->_TMP_SEL7_OUT,0,retain)
  __INIT_VAR(data__->_TMP_ADD4_OUT,0,retain)
}

// Code part
void COUNTERFBD_body__(COUNTERFBD *data__) {
  // Control execution
  if (!__GET_VAR(data__->EN)) {
    __SET_VAR(data__->,ENO,,__BOOL_LITERAL(FALSE));
    return;
  }
  else {
    __SET_VAR(data__->,ENO,,__BOOL_LITERAL(TRUE));
  }
  // Initialise TEMP variables @generate_c.cc L1201

  __SET_VAR(data__->,_TMP_SEL7_OUT,,SEL__INT__BOOL__INT__INT(
    (BOOL)__BOOL_LITERAL(TRUE),
    NULL,
    (BOOL)__GET_VAR(data__->RESET,),
    (INT)__GET_VAR(data__->_TMP_ADD4_OUT,),
    (INT)__GET_EXTERNAL(RESETCOUNTERVALUE,)));
  __SET_VAR(data__->,CNT,,__GET_VAR(data__->_TMP_SEL7_OUT,));
  __SET_VAR(data__->,OUT,,__GET_VAR(data__->CNT,));
  __SET_VAR(data__->,_TMP_ADD4_OUT,,ADD__INT__INT(
    (BOOL)__BOOL_LITERAL(TRUE),
    NULL,
    (UINT)2,
    (INT)1,
    (INT)__GET_VAR(data__->CNT,)));

  goto __end;

__end:
  return;
} // COUNTERFBD_body__() 





void COUNTERSFC_init__(COUNTERSFC *data__, BOOL retain) {
  __INIT_VAR(data__->EN,__BOOL_LITERAL(TRUE),retain)
  __INIT_VAR(data__->ENO,__BOOL_LITERAL(TRUE),retain)
  __INIT_VAR(data__->RESET,__BOOL_LITERAL(FALSE),retain)
  __INIT_VAR(data__->OUT,0,retain)
  __INIT_VAR(data__->CNT,0,retain)
  __INIT_EXTERNAL(INT,RESETCOUNTERVALUE,data__->RESETCOUNTERVALUE,retain)
  UINT i;
  data__->__nb_steps = 3;
  static const STEP temp_step = {{0, 0}, 0, {{0, 0}, 0}};
  for(i = 0; i < data__->__nb_steps; i++) {
    data__->__step_list[i] = temp_step;
  }
  __SET_VAR(data__->,__step_list[0].X,,1);
  data__->__nb_actions = 4;
  static const ACTION temp_action = {0, {0, 0}, 0, 0, {0, 0}, {0, 0}};
  for(i = 0; i < data__->__nb_actions; i++) {
    data__->__action_list[i] = temp_action;
  }
  data__->__nb_transitions = 4;
  data__->__lasttick_time = __CURRENT_TIME;
}

// Steps definitions
#define START __step_list[0]
#define __SFC_START 0
#define RESETCOUNTER __step_list[1]
#define __SFC_RESETCOUNTER 1
#define COUNT __step_list[2]
#define __SFC_COUNT 2

// Actions definitions
#define __SFC_RESETCOUNTER_INLINE1 0
#define __SFC_RESETCOUNTER_INLINE2 1
#define __SFC_COUNT_INLINE3 2
#define __SFC_COUNT_INLINE4 3

// Code part
void COUNTERSFC_body__(COUNTERSFC *data__) {
  // Control execution
  if (!__GET_VAR(data__->EN)) {
    __SET_VAR(data__->,ENO,,__BOOL_LITERAL(FALSE));
    return;
  }
  else {
    __SET_VAR(data__->,ENO,,__BOOL_LITERAL(TRUE));
  }
  // Initialise TEMP variables @generate_c.cc L1201

  INT i;
  TIME elapsed_time, current_time;

  // Calculate elapsed_time
  current_time = __CURRENT_TIME;
  elapsed_time = __time_sub(current_time, data__->__lasttick_time);
  data__->__lasttick_time = current_time;
  // Transitions initialization
  if (__DEBUG) {
    for (i = 0; i < data__->__nb_transitions; i++) {
      data__->__transition_list[i] = data__->__debug_transition_list[i];
    }
  }
  // Steps initialization
  for (i = 0; i < data__->__nb_steps; i++) {
    data__->__step_list[i].prev_state = __GET_VAR(data__->__step_list[i].X);
    if (__GET_VAR(data__->__step_list[i].X)) {
      data__->__step_list[i].T.value = __time_add(data__->__step_list[i].T.value, elapsed_time);
    }
  }
  // Actions initialization
  for (i = 0; i < data__->__nb_actions; i++) {
    __SET_VAR(data__->,__action_list[i].state,,0);
    data__->__action_list[i].set = 0;
    data__->__action_list[i].reset = 0;
    if (__time_cmp(data__->__action_list[i].set_remaining_time, __time_to_timespec(1, 0, 0, 0, 0, 0)) > 0) {
      data__->__action_list[i].set_remaining_time = __time_sub(data__->__action_list[i].set_remaining_time, elapsed_time);
      if (__time_cmp(data__->__action_list[i].set_remaining_time, __time_to_timespec(1, 0, 0, 0, 0, 0)) <= 0) {
        data__->__action_list[i].set_remaining_time = __time_to_timespec(1, 0, 0, 0, 0, 0);
        data__->__action_list[i].set = 1;
      }
    }
    if (__time_cmp(data__->__action_list[i].reset_remaining_time, __time_to_timespec(1, 0, 0, 0, 0, 0)) > 0) {
      data__->__action_list[i].reset_remaining_time = __time_sub(data__->__action_list[i].reset_remaining_time, elapsed_time);
      if (__time_cmp(data__->__action_list[i].reset_remaining_time, __time_to_timespec(1, 0, 0, 0, 0, 0)) <= 0) {
        data__->__action_list[i].reset_remaining_time = __time_to_timespec(1, 0, 0, 0, 0, 0);
        data__->__action_list[i].reset = 1;
      }
    }
  }

  // Transitions fire test
  if (__GET_VAR(data__->START.X)) {
    __SET_VAR(data__->,__transition_list[0],,__GET_VAR(data__->RESET,));
    if (__DEBUG) {
      __SET_VAR(data__->,__debug_transition_list[0],,__GET_VAR(data__->__transition_list[0]));
    }
  }
  else {
    if (__DEBUG) {
      __SET_VAR(data__->,__debug_transition_list[0],,__GET_VAR(data__->RESET,));
    }
    __SET_VAR(data__->,__transition_list[0],,0);
  }
  if (__GET_VAR(data__->RESETCOUNTER.X)) {
    __SET_VAR(data__->,__transition_list[1],,!(__GET_VAR(data__->RESET,)));
    if (__DEBUG) {
      __SET_VAR(data__->,__debug_transition_list[1],,__GET_VAR(data__->__transition_list[1]));
    }
  }
  else {
    if (__DEBUG) {
      __SET_VAR(data__->,__debug_transition_list[1],,!(__GET_VAR(data__->RESET,)));
    }
    __SET_VAR(data__->,__transition_list[1],,0);
  }
  if (__GET_VAR(data__->START.X)) {
    __SET_VAR(data__->,__transition_list[2],,!(__GET_VAR(data__->RESET,)));
    if (__DEBUG) {
      __SET_VAR(data__->,__debug_transition_list[2],,__GET_VAR(data__->__transition_list[2]));
    }
  }
  else {
    if (__DEBUG) {
      __SET_VAR(data__->,__debug_transition_list[2],,!(__GET_VAR(data__->RESET,)));
    }
    __SET_VAR(data__->,__transition_list[2],,0);
  }
  if (__GET_VAR(data__->COUNT.X)) {
    __SET_VAR(data__->,__transition_list[3],,__GET_VAR(data__->RESET,));
    if (__DEBUG) {
      __SET_VAR(data__->,__debug_transition_list[3],,__GET_VAR(data__->__transition_list[3]));
    }
  }
  else {
    if (__DEBUG) {
      __SET_VAR(data__->,__debug_transition_list[3],,__GET_VAR(data__->RESET,));
    }
    __SET_VAR(data__->,__transition_list[3],,0);
  }

  // Transitions reset steps
  if (__GET_VAR(data__->__transition_list[0])) {
    __SET_VAR(data__->,START.X,,0);
  }
  if (__GET_VAR(data__->__transition_list[1])) {
    __SET_VAR(data__->,RESETCOUNTER.X,,0);
  }
  if (__GET_VAR(data__->__transition_list[2])) {
    __SET_VAR(data__->,START.X,,0);
  }
  if (__GET_VAR(data__->__transition_list[3])) {
    __SET_VAR(data__->,COUNT.X,,0);
  }

  // Transitions set steps
  if (__GET_VAR(data__->__transition_list[0])) {
    __SET_VAR(data__->,RESETCOUNTER.X,,1);
    data__->RESETCOUNTER.T.value = __time_to_timespec(1, 0, 0, 0, 0, 0);
  }
  if (__GET_VAR(data__->__transition_list[1])) {
    __SET_VAR(data__->,START.X,,1);
    data__->START.T.value = __time_to_timespec(1, 0, 0, 0, 0, 0);
  }
  if (__GET_VAR(data__->__transition_list[2])) {
    __SET_VAR(data__->,COUNT.X,,1);
    data__->COUNT.T.value = __time_to_timespec(1, 0, 0, 0, 0, 0);
  }
  if (__GET_VAR(data__->__transition_list[3])) {
    __SET_VAR(data__->,START.X,,1);
    data__->START.T.value = __time_to_timespec(1, 0, 0, 0, 0, 0);
  }

  // Steps association
  // RESETCOUNTER action associations
  {
    char active = __GET_VAR(data__->RESETCOUNTER.X);
    char activated = active && !data__->RESETCOUNTER.prev_state;
    char desactivated = !active && data__->RESETCOUNTER.prev_state;

    if (active)       {__SET_VAR(data__->,__action_list[__SFC_RESETCOUNTER_INLINE1].state,,1);};
    if (desactivated) {__SET_VAR(data__->,__action_list[__SFC_RESETCOUNTER_INLINE1].state,,0);};

    if (active)       {__SET_VAR(data__->,__action_list[__SFC_RESETCOUNTER_INLINE2].state,,1);};
    if (desactivated) {__SET_VAR(data__->,__action_list[__SFC_RESETCOUNTER_INLINE2].state,,0);};

  }

  // COUNT action associations
  {
    char active = __GET_VAR(data__->COUNT.X);
    char activated = active && !data__->COUNT.prev_state;
    char desactivated = !active && data__->COUNT.prev_state;

    if (active)       {__SET_VAR(data__->,__action_list[__SFC_COUNT_INLINE3].state,,1);};
    if (desactivated) {__SET_VAR(data__->,__action_list[__SFC_COUNT_INLINE3].state,,0);};

    if (active)       {__SET_VAR(data__->,__action_list[__SFC_COUNT_INLINE4].state,,1);};
    if (desactivated) {__SET_VAR(data__->,__action_list[__SFC_COUNT_INLINE4].state,,0);};

  }


  // Actions state evaluation
  for (i = 0; i < data__->__nb_actions; i++) {
    if (data__->__action_list[i].set) {
      data__->__action_list[i].set_remaining_time = __time_to_timespec(1, 0, 0, 0, 0, 0);
      data__->__action_list[i].stored = 1;
    }
    if (data__->__action_list[i].reset) {
      data__->__action_list[i].reset_remaining_time = __time_to_timespec(1, 0, 0, 0, 0, 0);
      data__->__action_list[i].stored = 0;
    }
    __SET_VAR(data__->,__action_list[i].state,,__GET_VAR(data__->__action_list[i].state) | data__->__action_list[i].stored);
  }

  // Actions execution
  if(__GET_VAR(data__->__action_list[__SFC_RESETCOUNTER_INLINE1].state)) {
    __SET_VAR(data__->,CNT,,__GET_EXTERNAL(RESETCOUNTERVALUE,));
  }

  if(__GET_VAR(data__->__action_list[__SFC_RESETCOUNTER_INLINE2].state)) {
    __SET_VAR(data__->,OUT,,__GET_VAR(data__->CNT,));
  }

  if(__GET_VAR(data__->__action_list[__SFC_COUNT_INLINE3].state)) {
    __SET_VAR(data__->,CNT,,(__GET_VAR(data__->CNT,) + 1));
  }

  if(__GET_VAR(data__->__action_list[__SFC_COUNT_INLINE4].state)) {
    __SET_VAR(data__->,OUT,,__GET_VAR(data__->CNT,));
  }



  goto __end;

__end:
  return;
} // COUNTERSFC_body__() 

// Steps undefinitions
#undef START
#undef __SFC_START
#undef RESETCOUNTER
#undef __SFC_RESETCOUNTER
#undef COUNT
#undef __SFC_COUNT

// Actions undefinitions
#undef __SFC_RESETCOUNTER_INLINE1
#undef __SFC_RESETCOUNTER_INLINE2
#undef __SFC_COUNT_INLINE3
#undef __SFC_COUNT_INLINE4





void COUNTERIL_init__(COUNTERIL *data__, BOOL retain) {
  __INIT_VAR(data__->EN,__BOOL_LITERAL(TRUE),retain)
  __INIT_VAR(data__->ENO,__BOOL_LITERAL(TRUE),retain)
  __INIT_VAR(data__->CNT,0,retain)
  __INIT_VAR(data__->RESET,__BOOL_LITERAL(FALSE),retain)
  __INIT_VAR(data__->OUT,0,retain)
  __INIT_EXTERNAL(INT,RESETCOUNTERVALUE,data__->RESETCOUNTERVALUE,retain)
}

// Code part
void COUNTERIL_body__(COUNTERIL *data__) {
  // Control execution
  if (!__GET_VAR(data__->EN)) {
    __SET_VAR(data__->,ENO,,__BOOL_LITERAL(FALSE));
    return;
  }
  else {
    __SET_VAR(data__->,ENO,,__BOOL_LITERAL(TRUE));
  }
  // Initialise TEMP variables @generate_c.cc L1201

  __IL_DEFVAR_T __IL_DEFVAR;
  __IL_DEFVAR_T __IL_DEFVAR_BACK;
  __IL_DEFVAR.BOOLvar = __GET_VAR(data__->RESET,);
  if (__IL_DEFVAR.BOOLvar) goto RESETCNT;
  __IL_DEFVAR.INTvar = __GET_VAR(data__->CNT,);
  __IL_DEFVAR.INTvar += 1;
  goto QUITFB;
  RESETCNT:
  ;
  __IL_DEFVAR.INTvar = __GET_EXTERNAL(data__->RESETCOUNTERVALUE,);
  QUITFB:
  ;
  __SET_VAR(data__->,CNT,,__IL_DEFVAR.INTvar);
  __SET_VAR(data__->,OUT,,__IL_DEFVAR.INTvar);

  goto __end;

__end:
  return;
} // COUNTERIL_body__() 





void COUNTERLD_init__(COUNTERLD *data__, BOOL retain) {
  __INIT_VAR(data__->EN,__BOOL_LITERAL(TRUE),retain)
  __INIT_VAR(data__->ENO,__BOOL_LITERAL(TRUE),retain)
  __INIT_VAR(data__->RESET,__BOOL_LITERAL(FALSE),retain)
  __INIT_VAR(data__->OUT,0,retain)
  __INIT_VAR(data__->CNT,0,retain)
  __INIT_EXTERNAL(INT,RESETCOUNTERVALUE,data__->RESETCOUNTERVALUE,retain)
  __INIT_VAR(data__->_TMP_SEL7_OUT,0,retain)
  __INIT_VAR(data__->_TMP_ADD4_OUT,0,retain)
}

// Code part
void COUNTERLD_body__(COUNTERLD *data__) {
  // Control execution
  if (!__GET_VAR(data__->EN)) {
    __SET_VAR(data__->,ENO,,__BOOL_LITERAL(FALSE));
    return;
  }
  else {
    __SET_VAR(data__->,ENO,,__BOOL_LITERAL(TRUE));
  }
  // Initialise TEMP variables @generate_c.cc L1201

  __SET_VAR(data__->,_TMP_SEL7_OUT,,SEL__INT__BOOL__INT__INT(
    (BOOL)__BOOL_LITERAL(TRUE),
    NULL,
    (BOOL)__GET_VAR(data__->RESET,),
    (INT)__GET_VAR(data__->_TMP_ADD4_OUT,),
    (INT)__GET_EXTERNAL(RESETCOUNTERVALUE,)));
  __SET_VAR(data__->,CNT,,__GET_VAR(data__->_TMP_SEL7_OUT,));
  __SET_VAR(data__->,OUT,,__GET_VAR(data__->CNT,));
  __SET_VAR(data__->,_TMP_ADD4_OUT,,ADD__INT__INT(
    (BOOL)__BOOL_LITERAL(TRUE),
    NULL,
    (UINT)2,
    (INT)1,
    (INT)__GET_VAR(data__->CNT,)));

  goto __end;

__end:
  return;
} // COUNTERLD_body__() 





void PLC_PRG_init__(PLC_PRG *data__, BOOL retain) {
  __INIT_VAR(data__->RESET,__BOOL_LITERAL(FALSE),retain)
  __INIT_VAR(data__->CNT1,0,retain)
  __INIT_VAR(data__->CNT2,0,retain)
  __INIT_VAR(data__->CNT3,0,retain)
  __INIT_VAR(data__->CNT4,0,retain)
  __INIT_VAR(data__->CNT5,0,retain)
  COUNTERST_init__(&data__->COUNTERST0,retain);
  COUNTERFBD_init__(&data__->COUNTERFBD0,retain);
  COUNTERSFC_init__(&data__->COUNTERSFC0,retain);
  COUNTERIL_init__(&data__->COUNTERIL0,retain);
  COUNTERLD_init__(&data__->COUNTERLD0,retain);
  __INIT_VAR(data__->AVCNT,0,retain)
  __INIT_VAR(data__->_TMP_AVERAGEVAL17_OUT,0,retain)
}

// Code part
void PLC_PRG_body__(PLC_PRG *data__) {
  // Initialise TEMP variables in generate_c.cc L1389

  __SET_VAR(data__->COUNTERST0.,RESET,,__GET_VAR(data__->RESET,));
  COUNTERST_body__(&data__->COUNTERST0);
  __SET_VAR(data__->,CNT1,,__GET_VAR(data__->COUNTERST0.OUT,));
  __SET_VAR(data__->,_TMP_AVERAGEVAL17_OUT,,AVERAGEVAL(
    (BOOL)__BOOL_LITERAL(TRUE),
    NULL,
    (INT)__GET_VAR(data__->CNT1,),
    (INT)__GET_VAR(data__->CNT2,),
    (INT)__GET_VAR(data__->CNT3,),
    (INT)__GET_VAR(data__->CNT4,),
    (INT)__GET_VAR(data__->CNT5,)));
  __SET_VAR(data__->,AVCNT,,__GET_VAR(data__->_TMP_AVERAGEVAL17_OUT,));
  __SET_VAR(data__->COUNTERFBD0.,RESET,,__GET_VAR(data__->RESET,));
  COUNTERFBD_body__(&data__->COUNTERFBD0);
  __SET_VAR(data__->,CNT2,,__GET_VAR(data__->COUNTERFBD0.OUT,));
  __SET_VAR(data__->COUNTERSFC0.,RESET,,__GET_VAR(data__->RESET,));
  COUNTERSFC_body__(&data__->COUNTERSFC0);
  __SET_VAR(data__->,CNT3,,__GET_VAR(data__->COUNTERSFC0.OUT,));
  __SET_VAR(data__->COUNTERIL0.,RESET,,__GET_VAR(data__->RESET,));
  COUNTERIL_body__(&data__->COUNTERIL0);
  __SET_VAR(data__->,CNT4,,__GET_VAR(data__->COUNTERIL0.OUT,));
  __SET_VAR(data__->COUNTERLD0.,RESET,,__GET_VAR(data__->RESET,));
  COUNTERLD_body__(&data__->COUNTERLD0);
  __SET_VAR(data__->,CNT5,,__GET_VAR(data__->COUNTERLD0.OUT,));

  goto __end;

__end:
  return;
} // PLC_PRG_body__() 





void PLC_PRG_Input(PLC_PRG *data__){
}
void PLC_PRG_Output(PLC_PRG *data__){
}