import curses, math, random, time

def main(stdscr):
    curses.curs_set(0)
    stdscr.nodelay(1)
    curses.start_color()
    curses.use_default_colors()

    curses.init_pair(1, curses.COLOR_GREEN, -1)
    curses.init_pair(2, curses.COLOR_CYAN, -1)
    curses.init_pair(3, curses.COLOR_RED, -1)
    curses.init_pair(4, curses.COLOR_YELLOW, -1)
    curses.init_pair(5, curses.COLOR_BLUE, -1)
    curses.init_pair(6, curses.COLOR_MAGENTA, -1)

    sh, sw = stdscr.getmaxyx()
    drops = [random.randint(-sh, 0) for _ in range(sw)]
    drop_colors = [random.choice([1, 2, 4, 6]) for _ in range(sw)]
    chars = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ@#$%&*"
    stars = [(random.randint(0, sh-1), random.randint(0, sw-1)) for _ in range(80)]
    angle = 0.0

    while True:
        if stdscr.getch() != -1:
            break

        nh, nw = stdscr.getmaxyx()
        if (nh, nw) != (sh, sw):
            sh, sw = nh, nw
            drops = [random.randint(-sh, 0) for _ in range(sw)]
            drop_colors = [random.choice([1, 2, 4, 6]) for _ in range(sw)]
            stars = [(random.randint(0, sh-1), random.randint(0, sw-1)) for _ in range(80)]

        stdscr.erase()

        # 1. خلفية الحروف الملونة المتساقطة
        for i in range(sw - 1):
            y = drops[i]
            base_col = drop_colors[i]
            for tail in range(7):
                ty = y - tail
                if 0 <= ty < sh - 1:
                    col = curses.color_pair(4 if tail == 0 else base_col)
                    attr = curses.A_BOLD if tail < 2 else curses.A_DIM
                    try:
                        stdscr.addch(ty, i, random.choice(chars), col | attr)
                    except curses.error:
                        pass
            drops[i] = y + 1 if y < sh + 7 else random.randint(-15, 0)

        # 2. النجوم المتلألئة
        for sy, sx in stars:
            if 0 <= sy < sh - 1 and 0 <= sx < sw - 1:
                try:
                    scol = curses.color_pair(random.choice([2, 4, 6]))
                    stdscr.addch(sy, sx, random.choice(['*', '+', '.', '✦']), scol | curses.A_BOLD)
                except curses.error:
                    pass

        # 3. الكرة الأرضية ثلاثية الأبعاد الكبيرة
        cy, cx = sh // 2 - 1, sw // 2
        R = max(4, min(sh // 2 - 3, sw // 3 - 2))
        if R > 3:
            for y in range(-R, R + 1):
                for x in range(-R * 2, R * 2 + 1):
                    nx = x / (R * 2.0)
                    ny = y / float(R)
                    r2 = nx * nx + ny * ny
                    if r2 <= 1.0:
                        nz = math.sqrt(max(0.0, 1.0 - r2))
                        lon = math.atan2(nx, nz) + angle
                        lat = math.asin(max(-1.0, min(1.0, ny)))
                        continent = math.sin(lon * 3) * math.cos(lat * 3) + math.sin(lon * 5 + lat * 2) * 0.5
                        py, px = cy + y, cx + x
                        if 0 <= py < sh - 1 and 0 <= px < sw - 1:
                            try:
                                if continent > 0.12:
                                    stdscr.addch(py, px, '#', curses.color_pair(1) | curses.A_BOLD)
                                else:
                                    stdscr.addch(py, px, '~', curses.color_pair(5) | curses.A_BOLD)
                            except curses.error:
                                pass

        # 4. تحذير خطير يومض باستمرار في الأسفل
        if int(time.time() * 4) % 2 == 0:
            warn1 = " [ !!! CRITICAL SYSTEM ALERT: GLOBAL BREACH DETECTED !!! ] "
            warn2 = " >>> WARNING: UNAUTHORIZED ACCESS IN PROGRESS <<< "
            try:
                if sh > 4 and sw > len(warn1):
                    stdscr.addstr(sh - 3, (sw - len(warn1)) // 2, warn1, curses.color_pair(3) | curses.A_BOLD | curses.A_REVERSE)
                if sh > 3 and sw > len(warn2):
                    stdscr.addstr(sh - 2, (sw - len(warn2)) // 2, warn2, curses.color_pair(3) | curses.A_BOLD)
            except curses.error:
                pass

        stdscr.refresh()
        angle += 0.12
        time.sleep(0.06)

curses.wrapper(main)
