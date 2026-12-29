"""Starts a real Fabric server with Point Blank and plays the pack through console commands.
Only run this if you accept the Minecraft EULA: https://aka.ms/MinecraftEULA
Usage: python tests/game_test.py setup | run"""
import hashlib, json, os, pathlib, queue, re, subprocess, sys, threading, time, urllib.parse

from net import get

MC = '26.1.2'
ROOT = pathlib.Path(__file__).resolve().parent.parent
DIR = ROOT / 'test-server'
MODS = ['fabric-api', 'geckolib', 'vics-point-blank', 'carpet']   # carpet adds simulated players, for testing only


def setup():
    (DIR / 'mods').mkdir(parents=True, exist_ok=True)
    todo, done = list(MODS), set()
    while todo:
        project = todo.pop(0)
        pid = json.loads(get(f'https://api.modrinth.com/v2/project/{project}'))['id']
        if pid in done:
            continue
        done.add(pid)
        for game in (MC, '26.1.1', '26.1'):   # some mods list only the first 26.1 version
            q = urllib.parse.urlencode({'loaders': '["fabric"]', 'game_versions': f'["{game}"]'})
            versions = json.loads(get(f'https://api.modrinth.com/v2/project/{pid}/version?{q}'))
            if versions or project != 'carpet':
                break
        if not versions:
            sys.exit(f'No Fabric {MC} build of {project} on Modrinth')
        v = next((x for x in versions if x['version_type'] == 'release'), versions[0])
        f = next((x for x in v['files'] if x['primary']), v['files'][0])
        data = get(f['url'])
        if hashlib.sha512(data).hexdigest() != f['hashes']['sha512']:
            sys.exit(f'Bad download: {f["filename"]}')
        (DIR / 'mods' / os.path.basename(f['filename'])).write_bytes(data)
        print('Downloaded', f['filename'])
        todo += [d['project_id'] for d in v['dependencies'] if d['dependency_type'] == 'required' and d.get('project_id')]
    loader = json.loads(get(f'https://meta.fabricmc.net/v2/versions/loader/{MC}'))[0]['loader']['version']
    installer = json.loads(get('https://meta.fabricmc.net/v2/versions/installer'))[0]['version']
    (DIR / 'server.jar').write_bytes(get(f'https://meta.fabricmc.net/v2/versions/loader/{MC}/{loader}/{installer}/server/jar'))
    (DIR / 'eula.txt').write_text('eula=true\n')
    (DIR / 'server.properties').write_text(
        'level-type=obpb\\:one_block\nonline-mode=false\nserver-ip=127.0.0.1\nview-distance=4\n'
        'simulation-distance=4\npause-when-empty-seconds=-1\nmax-tick-time=-1\n')


class Server:
    def __init__(self, command):
        self.p = subprocess.Popen(command, cwd=DIR, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                  stderr=subprocess.STDOUT, text=True, encoding='utf-8', errors='replace', bufsize=1)
        self.q, self.log, self.n = queue.Queue(), [], 0
        threading.Thread(target=self.read, daemon=True).start()

    def read(self):
        for line in self.p.stdout:
            print(line, end='', flush=True)
            self.log.append(line)
            self.q.put(line)
        self.q.put(None)

    def until(self, pattern, timeout):
        end, seen = time.time() + timeout, []
        while True:
            try:
                line = self.q.get(timeout=max(0.01, end - time.time()))
            except queue.Empty:
                sys.exit(f'Timed out waiting for: {pattern}')
            if line is None:
                sys.exit('The server stopped early. Read the log above.')
            seen.append(line)
            if re.search(pattern, line):
                return seen

    def cmd(self, command):
        """Runs one command and returns everything the server printed for it."""
        self.n += 1
        self.p.stdin.write(f'{command}\nscoreboard players set #sync obpb {self.n}\n')
        self.p.stdin.flush()
        return ''.join(self.until(rf'#sync to {self.n}\b', 60)[:-1])

    def score(self, who, objective='obpb'):
        m = re.search(r'has (-?\d+) \[', self.cmd(f'scoreboard players get {who} {objective}'))
        return int(m.group(1)) if m else None

    def passes(self, test):
        return 'Test passed' in self.cmd(f'execute {test}')

    def wait(self, test, seconds=30):
        end = time.time() + seconds
        while time.time() < end:
            if test():
                return True
            time.sleep(0.3)
        return False


def play(s, check, marker):
    """Two simulated players join, mine the block, and fight a deathmatch."""
    ann, ben = 'ObpbAnn', 'ObpbBen'

    def near(name, x, y, z, r, where='minecraft:overworld'):
        return s.passes(f'in {where} positioned {x} {y} {z} if entity @a[name={name},distance=..{r}]')

    def border(where='obpb:arena'):
        m = re.search(r'currently (\d+)', s.cmd(f'execute in {where} run worldborder get'))
        return int(m.group(1)) if m else None

    s.cmd('function obpb:admin/deathmatch_off')
    s.cmd('kill @e[type=minecraft:item]')
    s.cmd(f'player {ann} spawn at 0.5 65 0.5')
    check('a player can join and starts on the block', s.wait(lambda: near(ann, 0.5, 65, 0.5, 1), 60))
    before = s.score(marker)
    s.cmd(f'player {ann} look down')
    s.cmd(f'player {ann} attack continuous')
    mined = s.wait(lambda: s.score(marker) >= before + 5, 90)
    s.cmd(f'player {ann} stop')
    time.sleep(1)
    check('a player can mine the block 5 times', mined, f'(breaks {s.score(marker) - before})')
    check('mining does not drop the player into the void', near(ann, 0.5, 65, 0.5, 1.5), s.cmd(f'data get entity {ann} Pos').strip()[-90:])
    s.cmd(f'player {ben} spawn at 0.5 65 0.5')
    check('a second player can join', s.wait(lambda: near(ben, 0.5, 65, 0.5, 3), 60))
    s.cmd('clear @a')
    world_before = border('minecraft:overworld')
    s.cmd('scoreboard players set #dm_on obpb 1')
    left = s.score('#dm_left')
    time.sleep(3)
    check('the 30 minute countdown runs', 0 < left <= 36000 and s.score('#dm_left') < left, f'({left} ticks left)')
    s.cmd('scoreboard players set #dm_left obpb 700')   # skip to the last 35 seconds
    started = s.wait(lambda: s.score('#dm') == 1, 90)
    check('the deathmatch starts when the countdown ends', started, f'(left {s.score("#dm_left")}, prep {s.score("#prep")})')
    if not started:
        return
    for name in (ann, ben):
        check(f'{name} is teleported into the arena', near(name, 0, -60, 0, 70, 'obpb:arena'), s.cmd(f'data get entity {name} Pos').strip()[-90:])
        check(f'{name} has a gun', s.passes(f'if items entity {name} container.* #obpb:all_guns'))
    check('the arena is built', s.passes('in obpb:arena if block 7 -60 7 minecraft:polished_blackstone_bricks')
          and s.passes('in obpb:arena if block 0 -61 0 minecraft:stone_bricks'))
    check('the border starts at full size', border() == 96, f'({border()})')
    check('fighting starts after the grace period', s.wait(lambda: s.score('#dm') == 2, 40))
    first = border()
    time.sleep(10)
    second = border()
    check('the border keeps closing in', second < first <= 96, f'({first} then {second})')
    check('the island border is untouched', border('minecraft:overworld') == world_before, f'({world_before})')
    s.cmd(f'execute in minecraft:overworld run tp {ann} 0.5 65 0.5')
    check('players cannot leave the match', s.wait(lambda: near(ann, 0, -60, 0, 70, 'obpb:arena'), 5))
    s.cmd(f'execute in obpb:arena run tp {ben} 60 -60 0')
    check('the border hurts and kills players outside it', s.wait(lambda: s.score('#dm') == 3, 60), f'(state {s.score("#dm")})')
    check('the survivor wins', s.score('#alive') == 1 and s.passes(f'if entity @a[name={ann},tag=obpb.dm]'), f'(alive {s.score("#alive")})')
    check('the winner goes back to the island', s.wait(lambda: s.score('#dm') == 0 and near(ann, 0.5, 65, 0.5, 2), 30),
          s.cmd(f'data get entity {ann} Pos').strip()[-90:])
    check('the next countdown starts', s.score('#dm_left') > 35000, f'({s.score("#dm_left")} ticks)')
    # A solo test match, started and stopped by an admin
    s.cmd('function obpb:admin/deathmatch_start')
    check('an admin can start a match alone', s.wait(lambda: s.score('#dm') == 1, 60))
    s.cmd('function obpb:admin/deathmatch_stop')
    check('an admin can stop a match', s.wait(lambda: s.score('#dm') == 0 and near(ann, 0.5, 65, 0.5, 2), 15))
    s.cmd(f'player {ann} kill')


def run(command):
    failures = []

    def check(name, ok, detail=''):
        print(f'\n>>> {"PASS" if ok else "FAIL"}: {name} {detail}\n', flush=True)
        if not ok:
            failures.append(f'{name} {detail}')

    s = Server(command)
    s.until(r'Done \(', 900)
    # The pack's own setup releases the chunk when it finishes, so hold it only after that
    s.wait(lambda: s.score('#state') in (1, -1))
    s.cmd('forceload add 0 0')
    marker = '@e[type=minecraft:marker,tag=obpb.block,limit=1]'
    ready = s.wait(lambda: s.score('#state') == 1 and s.score(marker) is not None)
    check('the One Block world starts', ready, f'(state {s.score("#state")})')
    if ready:
        for i in range(1, 31):
            s.cmd('setblock 0 64 0 minecraft:air')
            if not s.wait(lambda: s.score(marker) == i, 10):
                break
        check('30 breaks are counted once each', s.score(marker) == 30, f'(count {s.score(marker)})')
        check('the block comes back', not s.passes('if block 0 64 0 #obpb:empty'))
        check('the breaks dropped loot', s.passes('positioned 0 65 0 if entity @e[type=minecraft:item,distance=..6]'))
        s.cmd('kill @e[type=minecraft:item]')
        s.cmd(f'scoreboard players set {marker} obpb 149')
        s.cmd('setblock 0 64 0 minecraft:air')
        check('phase 2 starts at 150', s.wait(lambda: s.score(marker, 'obpb.phase') == 2, 10))
        arsenal = json.loads((ROOT / 'builder' / 'arsenal.json').read_text(encoding='utf-8'))
        groups = {'guns': list(arsenal['guns']), 'ammo': list(arsenal['ammo']),
                  'attachments': [i for v in arsenal['attachments'].values() for i in v]}
        for group, ids in groups.items():
            missing = []
            for start in range(0, len(ids), 20):   # small batches: dropped items fall into the void
                s.cmd('kill @e[type=minecraft:item]')
                s.cmd(f'loot spawn 0.5 300 0.5 loot obpb:test/all_{group}')
                missing += [i for i in ids[start:start + 20]
                            if not s.passes(f'if entity @e[type=minecraft:item,nbt={{Item:{{id:"pointblank:{i}"}}}}]')]
            for i in missing:   # let Minecraft say why
                print(i, '->', s.cmd(f'clear @a pointblank:{i}'), flush=True)
            check(f'every Point Blank item exists: {group}', not missing, f'(missing: {", ".join(missing) or "none"})')
        s.cmd('kill @e[type=minecraft:item]')
        s.cmd('loot spawn 0.5 300 0.5 loot obpb:kit/t5/ammo50bmg')
        check('a gun drops with its ammo', all(
            s.passes(f'if entity @e[type=minecraft:item,nbt={{Item:{{id:"pointblank:{i}"}}}}]') for i in ('gm6lynx', 'ammo50bmg')))
        play(s, check, marker)
    bad = [x.strip() for x in s.log if 'obpb' in x and re.search(r'/(ERROR|WARN)\]|Failed to load|Couldn.t', x)]
    check('no errors about this pack in the log', not bad, '\n'.join(bad[:10]))
    s.p.stdin.write('stop\n')
    s.p.stdin.flush()
    try:
        s.p.wait(120)
    except subprocess.TimeoutExpired:
        s.p.kill()
    summary = os.environ.get('GITHUB_STEP_SUMMARY')
    if summary:
        with open(summary, 'a', encoding='utf-8') as f:
            f.write('## Game test\n' + ('\n'.join(f'- FAILED: {x}' for x in failures) or 'Everything passed on a real Fabric server.') + '\n')
    if failures:
        sys.exit('FAILED:\n' + '\n'.join(failures))
    print('Game test passed')


if __name__ == '__main__':
    if sys.argv[1:] == ['setup']:
        setup()
    else:
        run(sys.argv[2:] or ['java', '-Xmx3G', '-jar', 'server.jar', 'nogui'])
