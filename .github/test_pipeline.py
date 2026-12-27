"""Dry run of the pipeline scripts: one C file instead of Android."""
import os, shutil, subprocess, sys, yaml
steps = {s['name']: s for s in yaml.safe_load(open('.github/workflows/pixelos-build.yml'))['jobs']['g1']['steps'] if 'name' in s}
S = '/tmp/sim'; A = S + '/aosp'; shutil.rmtree(S, ignore_errors=True)
def write(p, t, x=False):
    os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w').write(t)
    if x: os.chmod(p, 0o755)
stubs = {'sudo': 'while :; do case "$1" in -u) shift 2;; -H) shift;; *) break;; esac; done\n"$@"', 'swapoff': 'exit 4', 'swapon': ':', 'btrfs': ':', 'systemctl': ':', 'pkill': ':',
         'dmesg': ':', 'journalctl': ':', 'sleep': 'exec /bin/sleep 1', 'df': 'printf "Avail\\n50G\\n"',
         'systemd-run': 'while [ "$1" != sudo ]; do shift; done\n"$@"',
         'gh': 'case "$*" in *"/zip"*) cat %s/saved.zip;; *) echo 1;; esac' % S}
for n, b in stubs.items(): write(f'{S}/bin/{n}', '#!/bin/bash\n' + b + '\n', True)
write(A + '/hello.c', 'int main(void){return 0;}\n')
write(A + '/out/.cfg_id', '4k-noabi\n')
write(A + '/out/combined-custom_cf.ninja', 'rule cc\n  command = cc $in -o $out\nbuild out/hello: cc hello.c\nbuild systemimage: phony out/hello\n' +
      ''.join(f'build {t}: phony out/hello\n' for t in 'systemextimage productimage vendorimage bootimage initbootimage vendorbootimage vbmetaimage vbmetasystemimage superimage'.split()))
os.makedirs(A + '/prebuilts/build-tools/linux-x86/bin'); os.symlink(shutil.which('ninja'), A + '/prebuilts/build-tools/linux-x86/bin/ninja')
os.makedirs(A + '/prebuilts/jdk/jdk21'); os.symlink(os.environ['JAVA_HOME'], A + '/prebuilts/jdk/jdk21/linux-x86')
os.makedirs(S + '/sys/module/zswap/parameters')
def run(name):
    for p in ('/tmp/diskstop',):
        if os.path.exists(p): os.remove(p)
    src = steps[name]['run'].replace('/aosp', A).replace('/sys/module', S + '/sys/module')
    env = {**os.environ, 'PATH': S + '/bin:' + os.environ['PATH'], 'GITHUB_OUTPUT': S + '/gho', 'USER': os.environ.get('USER', 'runner'),
           'GITHUB_REPOSITORY': 'a/b', 'GITHUB_RUN_ID': '1', 'GITHUB_JOB': 'test'}
    with open(S + '/log', 'w') as f:
        rc = subprocess.run(['bash', '-eo', 'pipefail', '-c', src], cwd=S, env=env, stdout=f, stderr=f, timeout=120).returncode
    if rc: print(open(S + '/log').read()[-3000:]); sys.exit(f'FAIL: step {name} exit {rc}')
    print('ok', name)
run('Build'); assert os.path.exists(A + '/out/hello'), 'FAIL: nothing compiled'
assert 'done=true' in open(S + '/gho').read(), 'FAIL: no done flag'
run('Pack out'); assert os.path.exists(A + '/out.tar.zst') and not os.path.exists(A + '/out'), 'FAIL: not packed'
subprocess.run(['zip', '-qj', S + '/saved.zip', A + '/out.tar.zst'], check=True); os.remove(A + '/out.tar.zst')
run('Restore saved out'); assert os.path.exists(A + '/out/hello') and os.path.exists(A + '/out/.cfg_id'), 'FAIL: restore lost files'
print('ALL OK')
