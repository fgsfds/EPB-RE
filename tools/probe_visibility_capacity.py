"""CPU-only capacity witness for the original pinned cansee function.

No gameplay, DOSBox game smoke, assets, native I/O or OS services are executed.
Optional Unicorn 2.1.4 is a research dependency, not a production-build dependency.
The original Build object/attribution remains pinned under tools/inputs/omf and
its license is retained in tools/data/BUILDLIC.TXT.
"""
from pathlib import Path
import argparse
import sys,json,struct,hashlib
ROOT=Path(__file__).resolve().parents[1]
from link_omf import load_module,link_section
SHA='2d2fe08148359770d6f839cfd7919dacfdc83957c5947efb26eca2110b9afee4'


def make_corridor(sectors):
 if not 1<=sectors<=1024:raise ValueError('Fixture sector count outside original map limit')
 sector_data=bytearray();wall_data=bytearray()
 for i in range(sectors):
  rec=bytearray(40);struct.pack_into('<hhiiHH',rec,0,i*4,4,-100,100,0,0);sector_data.extend(rec)
  coords=[(2*i,0),(2*i+2,0),(2*i+2,2),(2*i,2)]
  for j,(x,y)in enumerate(coords):
   neighbor=i+1 if j==1 and i+1<sectors else i-1 if j==3 and i>0 else -1
   nextwall=(i+1)*4+3 if j==1 and neighbor>=0 else (i-1)*4+1 if j==3 and neighbor>=0 else -1
   rec=bytearray(32);struct.pack_into('<iihhhh',rec,0,x,y,i*4+(j+1)%4,nextwall,neighbor,0);wall_data.extend(rec)
 return bytes(sector_data),bytes(wall_data)


def initialize():
 global unicorn,manifest,versions,module,publics
 import importlib
 unicorn=importlib.import_module('unicorn')
 if unicorn.__version__!='2.1.4':raise ValueError('Expected pinned optional Unicorn 2.1.4')
 constants=importlib.import_module('unicorn.x86_const')
 globals().update({n:getattr(constants,n)for n in dir(constants)if n.startswith('UC_X86_REG_')})
 manifest=json.loads((ROOT/'tools/inputs/omf/layout.json').read_text())
 versions=json.loads((ROOT/'tools/inputs/versions.json').read_text())
 module=load_module(ROOT/'tools/inputs/omf'/manifest['inputs'][SHA]['file'],SHA,include_locals=True)
 publics={name:(seg,off)for seg,off,name in module[1]}


def run(target,sectors):
 version=versions[target];objects=version['objects'];rows=[r for r in manifest['targets'][target]if r['sha256']==SHA]
 row=next(r for r in rows if r['section']==1)
 uc=unicorn.Uc(unicorn.UC_ARCH_X86,unicorn.UC_MODE_32)
 for size,base,*_ in objects:uc.mem_map(base,(size+4095)&~4095,unicorn.UC_PROT_ALL)
 for r in rows:
  payload,fixups=link_section(r,module,objects)
  for site,(kind,flags,owner,offset)in fixups.items():
   if kind not in (7,8):raise ValueError('Unsupported native LE relocation')
   absolute=objects[owner-1][1]+offset
   value=absolute-(site+4)if kind==8 else absolute
   struct.pack_into('<I',payload,site-r['address'],value&0xffffffff)
  uc.mem_write(r['address'],bytes(payload))
 def address(name):
  seg,offset=publics[name]
  if seg==1:return row['address']+offset
  bases={(row['bindings'][n][0],row['bindings'][n][1]-o)for n,(ss,o)in publics.items()if ss==seg and n in row['bindings']}
  if len(bases)!=1:raise ValueError('Ambiguous native section base')
  owner,base=bases.pop()
  return objects[owner-1][1]+base+offset
 sector=address('_sector');wall=address('_wall');work=address('_clipsectorlist')
 adjacent=address('_colnext')
 if adjacent!=work+1024:raise ValueError('Unexpected worklist/neighbor object layout')
 adjacent_before=struct.unpack('<I',uc.mem_read(adjacent,4))[0]
 uc.mem_write(address('_numsectors'),struct.pack('<h',sectors));uc.mem_write(address('_numwalls'),struct.pack('<h',sectors*4))
 sector_data,wall_data=make_corridor(sectors)
 uc.mem_write(sector,sector_data);uc.mem_write(wall,wall_data)
 writes=[]
 def memory_write(uc,access,address,size,value,data):
  if work<=address<work+2048:writes.append(dict(address=address,index=(address-work)//2,size=size,value=value,pc=uc.reg_read(UC_X86_REG_EIP)))
 uc.hook_add(unicorn.UC_HOOK_MEM_WRITE,memory_write)
 uc.mem_map(0x600000,0x110000);uc.mem_map(0x500000,0x1000)
 sentinel=0x500000;esp=0x700000-256
 uc.mem_write(esp,struct.pack('<5I',sentinel,2*sectors-1,1,0,sectors-1))
 for reg,value in [(UC_X86_REG_EAX,1),(UC_X86_REG_EDX,1),(UC_X86_REG_EBX,0),(UC_X86_REG_ECX,0),(UC_X86_REG_ESP,esp),(UC_X86_REG_ESI,0x11111111),(UC_X86_REG_EDI,0x22222222),(UC_X86_REG_EBP,0x33333333)]:uc.reg_write(reg,value)
 uc.emu_start(address('cansee_'),sentinel,count=10000000)
 if uc.reg_read(UC_X86_REG_EIP)!=sentinel:raise ValueError('Native witness did not return within bounded execution')
 result=uc.reg_read(UC_X86_REG_EAX)
 if result!=1 or uc.reg_read(UC_X86_REG_ESP)!=esp+20:raise ValueError('Unexpected native return or stack cleanup')
 for reg,value in [(UC_X86_REG_ESI,0x11111111),(UC_X86_REG_EDI,0x22222222),(UC_X86_REG_EBP,0x33333333)]:
  if uc.reg_read(reg)!=value:raise ValueError('Native callee-save mismatch')
 outside=[x for x in writes if x['index']>=512]
 return dict(target=target,sectors=sectors,walls=sectors*4,result=result,returned=True,worklist_address=work,writes=len(writes),max_index=max(x['index']for x in writes),out_of_declared_array=outside,adjacent_object='colnext[0] low16',adjacent_before=adjacent_before,adjacent_after=struct.unpack('<I',uc.mem_read(adjacent,4))[0],layout_valid=sectors<=1024 and sectors*4<=8192,queries=dict(x1=1,y1=1,z1=0,sect1=0,x2=2*sectors-1,y2=1,z2=0,sect2=sectors-1))


def probe():
 initialize()
 results=[run(target,count)for target in versions for count in (2,512,513)]
 for result in results:
  if (result['sectors']<=512)==bool(result['out_of_declared_array']):raise ValueError('Capacity boundary expectation failed')
  if result['writes']!=result['sectors']or result['max_index']!=result['sectors']-1:raise ValueError('Unexpected native worklist write sequence')
  if result['sectors']==513:
   event,=result['out_of_declared_array']
   if (event['index'],event['size'],event['value'])!=(512,2,512):raise ValueError('Unexpected native overflow operation')
   if result['adjacent_before']!=0 or result['adjacent_after']!=512:raise ValueError('Expected adjacent native object mutation did not occur')
 package=Path(unicorn.__file__).resolve().parent
 native_files={p.relative_to(package).as_posix():hashlib.sha256(p.read_bytes()).hexdigest()for p in package.rglob('*')if p.is_file()and (p.suffix in ('.dll','.dylib')or'.so'in p.name)}
 if not native_files:raise ValueError('Native emulator library identity is unavailable')
 return dict(scope='Isolated original native cansee function; no gameplay or DOSBox game smoke',emulator=unicorn.__version__,emulator_native_files=native_files,driver_sha256=hashlib.sha256(Path(__file__).read_bytes().replace(b'\r\n',b'\n')).hexdigest(),driver_hash_convention='UTF-8 source with CRLF normalized to LF, matching Git text',original_object_sha256=SHA,fixtures='Adjacent flat rectangular sectors with reciprocal portals; original sector/wall count limits respected.',results=results,limitations=['This is a native-function witness, not a claim about shipped EPB maps or whole-game loading.','Original engine code executes without patched function stubs; explicit LE relocation and initialized flat map data are supplied.','An out-of-declared-array write remains inside mapped writable native object3; successful native return is observed, not assumed.'])


def main():
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument('--dependencies',type=Path,help='Optional research dependency directory containing pinned Unicorn')
 parser.add_argument('--output',type=Path,required=True)
 args=parser.parse_args()
 if args.dependencies:sys.path.insert(0,str(args.dependencies.resolve()))
 result=probe();args.output.parent.mkdir(parents=True,exist_ok=True);args.output.write_text(json.dumps(result,indent=2)+'\n')
 print(json.dumps([dict(target=x['target'],sectors=x['sectors'],result=x['result'],max_index=x['max_index'],overflow_writes=len(x['out_of_declared_array']))for x in result['results']],indent=2))


if __name__=='__main__':main()
