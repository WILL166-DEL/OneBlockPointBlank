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


# A few landmarks: if these are right, every section of the arena was placed
LANDMARKS = ((15, -49, 15, 'minecraft:beacon'), (-16, -49, -16, 'minecraft:beacon'), (28, -60, -29, 'minecraft:black_concrete'),
             (-36, -46, 36, 'minecraft:emerald_block'), (36, -40, 36, '#minecraft:ice'), (0, -59, 0, 'minecraft:ochre_froglight'),
             (-42, -40, -42, 'minecraft:campfire'), (48, -56, 20, 'minecraft:sea_lantern'), (-74, -11, 74, 'minecraft:verdant_froglight'))


def landmarks(s):
    return [f'{x} {y} {z} {b}' for x, y, z, b in LANDMARKS if not s.passes(f'in obpb:arena if block {x} {y} {z} {b}')]


def play(s, check, marker):
    """Two simulated players join, mine the block, and fight a deathmatch."""
    ann, ben = 'TestAnn', 'TestBen'

    def near(name, x, y, z, r, where='minecraft:overworld'):
        return s.passes(f'in {where} positioned {x} {y} {z} if entity @a[name={name},distance=..{r}]')

    def border(where='obpb:arena'):
        m = re.search(r'currently (\d+)', s.cmd(f'execute in {where} run worldborder get'))
        return int(m.group(1)) if m else None

    s.cmd('function obpb:admin/deathmatch_off')
    s.cmd('kill @e[type=minecraft:item]')
    s.cmd(f'player {ann} spawn at 0.5 65 0.5 facing 0 90 in minecraft:overworld in survival')
    check('a player can join and starts on the block', s.wait(lambda: near(ann, 0.5, 65, 0.5, 1), 60))
    before = s.score(marker)
    s.cmd(f'player {ann} look down')
    s.cmd(f'player {ann} attack continuous')
    mined = s.wait(lambda: s.score(marker) >= before + 5, 90)
    s.cmd(f'player {ann} stop')
    time.sleep(1)
    check('a player can mine the block 5 times', mined, f'(breaks {s.score(marker) - before})')
    check('mining does not drop the player into the void', near(ann, 0.5, 65, 0.5, 1.5), s.cmd(f'data get entity {ann} Pos').strip()[-90:])
    s.cmd(f'player {ben} spawn at 0.5 65 0.5 facing 0 90 in minecraft:overworld in survival')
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
        check(f'{name} starts on a spawn pad', s.passes(f'as {name} at @s if block ~ ~-1 ~ #obpb:pad_lights'))
    wrong = landmarks(s)
    check('the arena is built', not wrong, f'(wrong: {wrong})')
    check('the border starts at full size', border() == 96, f'({border()})')
    check('fighting starts after the grace period', s.wait(lambda: s.score('#dm') == 2, 40))
    first = border()
    time.sleep(10)
    second = border()
    check('the border keeps closing in', second < first <= 96, f'({first} then {second})')
    check('the island border is untouched', border('minecraft:overworld') == world_before, f'({world_before})')
    s.cmd(f'execute in minecraft:overworld run tp {ann} 0.5 65 0.5')
    check('players cannot leave the match', s.wait(lambda: near(ann, 0, -60, 0, 70, 'obpb:arena'), 5))
    s.cmd(f'execute in obpb:arena run tp {ben} 60 -44 0')
    check('the border hurts and kills players outside it', s.wait(lambda: s.score('#dm') == 3, 60), f'(state {s.score("#dm")})')
    check('the survivor wins', s.score('#alive') == 1 and s.passes(f'if entity @a[name={ann},tag=obpb.dm]'), f'(alive {s.score("#alive")})')
    check('the winner goes back to the island', s.wait(lambda: s.score('#dm') == 0 and near(ann, 0.5, 65, 0.5, 2), 30),
          s.cmd(f'data get entity {ann} Pos').strip()[-90:])
    check('the next countdown starts', s.score('#dm_left') > 35000, f'({s.score("#dm_left")} ticks)')
    # Second match: a loser watches as a spectator, sudden death, and both go home
    s.cmd(f'player {ben} spawn at 0.5 65 0.5 facing 0 90 in minecraft:overworld in survival')
    s.wait(lambda: near(ben, 0.5, 65, 0.5, 3), 60)
    s.cmd('function obpb:admin/deathmatch_start')
    s.wait(lambda: s.score('#dm') == 2, 90)
    for n in (ann, ben):
        for k in ('rx', 'ry', 'rz'):
            s.cmd(f'scoreboard players get {n} obpb.{k}')
    s.cmd('scoreboard players set #time obpb 7490')
    check('sudden death starts if nobody has won', s.wait(lambda: s.passes(
        f'if entity @a[name={ann},nbt={{active_effects:[{{id:"minecraft:wither"}}]}}]'), 10))
    s.cmd(f'execute as {ben} run function obpb:dm/eliminate')
    check('a loser becomes a spectator in the arena', s.wait(lambda: s.passes(
        f'in obpb:arena positioned 0 -45 0 if entity @a[name={ben},gamemode=spectator,distance=..20]'), 10))
    check('both players go home in survival mode', s.wait(lambda: all(s.passes(
        f'in minecraft:overworld positioned 0.5 65 0.5 if entity @a[name={n},gamemode=survival,distance=..3]') for n in (ann, ben)), 30),
          ''.join(s.cmd(f'data get entity {n} {k}') for n in (ann, ben) for k in ('Pos', 'Dimension', 'playerGameType', 'Tags', 'Health')))
    s.cmd(f'player {ben} kill')
    time.sleep(1)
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


def upgrade(command):
    """Makes a world with version 1.1.0, arena included, then opens it with the new jar."""
    jar = DIR / 'mods' / 'oneblock-point-blank.jar'
    new = jar.read_bytes()
    props = DIR / 'server.properties'
    props.write_text(re.sub(r'level-name=.*\n', '', props.read_text()) + '\nlevel-name=upgrade\n')
    try:
        jar.write_bytes(get('https://github.com/WILL166-DEL/OneBlockPointBlank/releases/download/v1.1.0/oneblock-point-blank.jar'))
        s = Server(command)
        s.until(r'Done \(', 900)
        if not s.wait(lambda: s.score('#state') == 1):
            sys.exit('The 1.1.0 world did not start')
        s.cmd('execute in obpb:arena run forceload add -48 -48 47 47')
        s.p.stdin.write('stop\n')
        s.p.stdin.flush()
        s.p.wait(120)
    finally:
        jar.write_bytes(new)
    s = Server(command)
    s.until(r'Done \(', 900)
    for _ in range(140):   # the steps the countdown runs, one per tick
        s.cmd('function obpb:dm/prep')
    wrong = landmarks(s)
    arena = not wrong
    ok = arena and s.score('#state') == 1 and s.score('#dm_left') == 36000
    s.p.stdin.write('stop\n')
    s.p.stdin.flush()
    s.p.wait(120)
    print(f'\n>>> {"PASS" if ok else "FAIL"}: a 1.1.0 world gets the new arena when updated (wrong: {wrong})', flush=True)
    if not ok:
        sys.exit('FAILED: updating a 1.1.0 world')


if __name__ == '__main__':
    if sys.argv[1:] == ['setup']:
        setup()
    elif sys.argv[1:2] == ['upgrade']:
        upgrade(['java', '-Xmx3G', '-jar', 'server.jar', 'nogui'])
    else:
        run(sys.argv[2:] or ['java', '-Xmx3G', '-jar', 'server.jar', 'nogui'])
