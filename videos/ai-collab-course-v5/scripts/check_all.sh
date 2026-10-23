#!/bin/zsh
# hyperframes check on every chapter (pinned CLI, deterministic SwiftShader), JSON reports in work/check/
cd "${0:A:h}/.."
mkdir -p work/check
export HYPERFRAMES_SKIP_SKILLS=1 HYPERFRAMES_NO_TELEMETRY=1
for d in hf/ch*(/); do
  n=${d:t}
  (cd $d && npx --yes hyperframes@0.8.186 check --json --no-browser-gpu --timeout 30000 \
     --caption-zone "x0=0;y0=.865;x1=1;y1=1" > ../../work/check/$n.json 2> ../../work/check/$n.err)
  python3 -c "
import json,sys; d=json.load(open('work/check/$n.json'))
errs=[(k,f['code'],f.get('time'),f['message'][:120]) for k in ('lint','runtime','layout','motion','contrast','craft') for f in d[k].get('findings',[]) if f['severity']=='error']
warn=sum(d[k].get('warningCount',0) for k in ('lint','runtime','layout','motion','contrast','craft'))
print('$n', 'ok' if d['ok'] else 'FAIL', 'errors', len(errs), 'warnings', warn)
[print('   ', e) for e in errs]"
done
