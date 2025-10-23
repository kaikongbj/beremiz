#ifndef USE_NO_IRQ

#include "resource1_c.h"
#include "accessor.h"
#include "POUS.h"
#include"plc_app.h"
#define ENABLE 1
#define DISABLE 0
BOOL PLC_TASK;
PLC_PRG RESOURCE1__PLC_TASK_INSTANCE;
#define PLC_TASK_INSTANCE RESOURCE1__PLC_TASK_INSTANCE
void CB_PLC_PRG(void *arg){
PLC_PRG_body__(&PLC_TASK_INSTANCE);
}
void RESOURCE1_init__() {
BOOL retain;
retain = 0;
PLC_TASK=0;
PLC_PRG_init__(&PLC_TASK_INSTANCE,retain);
rte_create_task("plc_task_instance",100000,(void *)runPLC);
}
void RESOURCE1_run__(unsigned long tick) {
PLC_PRG_body__(&PLC_TASK_INSTANCE);
}

#endif
