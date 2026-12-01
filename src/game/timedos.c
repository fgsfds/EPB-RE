/* Complete EPB timer-client CODE. TaskHeader is a 16-byte prefix of the
 * original 32-byte allocation; it must never be used as the task stride.
 * A scheduled counter is an initialized, aligned writable unsigned word
 * that remains alive until its timer is removed. Counter overflow wraps.
 * The native scheduling helper requires a nonzero rate divisor.
 */
typedef struct TaskHeader { unsigned char prefix[12];volatile unsigned *counter; } TaskHeader;
typedef struct TimerSlot {TaskHeader *task;int used;} TimerSlot;
typedef char TimerWordWidthCheck[sizeof(int)==4 && sizeof(unsigned)==4?1:-1];
typedef char TaskHeaderWidthCheck[sizeof(TaskHeader)==16?1:-1];
typedef char TimerSlotWidthCheck[sizeof(TimerSlot)==8?1:-1];
extern int TimeStarted;
extern TimerSlot Timer[10];
extern TaskHeader *TS_ScheduleTask(void (*)(TaskHeader *),int,int,volatile unsigned *);
#pragma aux TS_ScheduleTask modify exact [eax ebx ecx edx];
extern void TS_Dispatch(void),TS_Shutdown(void);
#pragma aux TS_Dispatch modify exact [eax];
#pragma aux TS_Shutdown modify exact [eax];
extern int TS_Terminate(TaskHeader *);
#pragma aux TS_Terminate modify exact [eax];
static void IncrementCounter(TaskHeader *task) { ++*task->counter; }
int TIME_AddTimer(int rate,volatile unsigned *counter) {
 int i,index;
 if(!TimeStarted){for(i=0;i<10;++i)Timer[i].used=0;TimeStarted=1;}
 index=-1;
 for(i=0;i<10;++i)if(!Timer[i].used){index=i;break;}
 /* The active-field assignment is completed before the call. The task
  * field is a distinct scalar and is assigned after the helper returns. */
 if(index!=-1){Timer[index].task=TS_ScheduleTask(IncrementCounter,rate,(Timer[index].used=1),counter);TS_Dispatch();}
 return index;
}
void TIME_RemoveTimer(int index) {
 int i,active;
 if(index>=0 && index<10 && Timer[index].used){
  TS_Terminate(Timer[index].task);Timer[index].used=0;active=0;
  for(i=0;i<10;++i)if(Timer[i].used)++active;
  if(!active)TS_Shutdown();
 }
}
