#include <assert.h>
#include <errno.h>
#include <stdio.h>
#include "../../kernel/z50_banks.h"
int main(void) {
 struct z50_banks b={.enabled=1};
 unsigned int n,off;
 assert(z50_bank_check(&b,0,0,0,0)==-EINVAL);
 assert(z50_bank_check(&b,0,0,Z50_FEED_MAX+1,0)==-EINVAL);
 assert(z50_bank_check(&b,0,0xffffffff,2,0)==-EINVAL);
 for(n=0;n<18;n++){
  if(n>=2){
   assert(z50_bank_check(&b,n,0,1,0)==-EAGAIN);
   assert(z50_bank_event(&b,1<<11)==0);
   assert(z50_bank_check(&b,n,0,1,0)==-EAGAIN);
   assert(z50_bank_event(&b,1u<<((n%4<2?9:4)+(n&1)))==0);
  }
  for(off=0;off<Z50_BANK_BYTES;off+=Z50_FEED_MAX){
   assert(!z50_bank_check(&b,n,off,Z50_FEED_MAX,0));
   z50_bank_commit(&b,Z50_FEED_MAX,0);
   assert(z50_bank_check(&b,n,off,Z50_FEED_MAX,0)==-EINVAL);
  }
 }
 assert(z50_bank_event(&b,1<<10)==-EPROTO);
 assert(z50_bank_check(&b,18,0,1,0)==-EINVAL);
 b=(struct z50_banks){.enabled=1,.part=2};
 assert(z50_bank_event(&b,Z50_INPUT_EVENTS)==-EPROTO);
 b=(struct z50_banks){.enabled=1,.part=2};
 assert(!z50_bank_event(&b,1<<9));
 assert(z50_bank_event(&b,1<<9)==-EPROTO);
 b=(struct z50_banks){.enabled=1};
 z50_bank_commit(&b,82,1);
 assert(z50_bank_check(&b,1,0,1,0)==-EINVAL);
 puts("PASS bank IRQ, 18 parts, order, bounds, duplicate, missing, EOF");
}
