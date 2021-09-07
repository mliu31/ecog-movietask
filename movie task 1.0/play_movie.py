#!/usr/bin/env python

from psychopy import visual, event
import time
import math
import serial
import argparse
import os


def play_movie(subj, part, test):
    partnum = int(part)
    cmd = 'setterm -blank 0 -powersave off'
    if not test:
        import pyxid2 as pyxid
        print("Loaded pyxid")
        time.sleep(10)
        ss = serial.Serial('/dev/cu.usbserial-A900a32n')
        stim_tracker = pyxid.get_xid_devices()[0]

    win = visual.Window(screen=1, fullscr=True, allowGUI=False)   # Change back to True

    mov_fn = 'new_part%s.mp4' % partnum
    # mov_fn = 'short_part2.mp4'
    mov = visual.MovieStim3(win, mov_fn)
    mov.setSize(2 * (mov.size))

    try:
        os.makedirs('data/%s' % subj)
    except:
        pass
    now = time.localtime()
    mo, d, y, h, mi = (now.tm_mon, now.tm_mday, now.tm_year, now.tm_hour, now.tm_min)
    logfn = 'data/%s/part%s_%s.%s.%s_%s.%s.log' % (subj, part, mo, d, y, h, mi)
    logfile = open(logfn, 'w+')

    d = mov.duration
    # fps = mov.getFPS()
    # nframes = math.floor(d*fps)
    f = -1
    logfile.write('# Total duration : %s\n' % d)
    # logfile.write('# nFrames %i at %.3f FPS\n' % (nframes, fps))
    logfile.write('FNUM START END DUR\n')

    for i in range(20):
        time.sleep(.5)
    if not test:
        stim_tracker.activate_line(1)

    time.sleep(1)

    t = -1
    npulses = 0
    # mov.setAutoDraw(True)
    while mov.status != -1:
        mov.draw()
        win.flip()

        if t < 1:
            t = time.time()
            # lt = 0.
        ttt = time.time()

        # n = mov.getCurrentFrameNumber()
        # if n != f:
        #    if t<0:
        #        t = time.time()
        #        lt = 0
        #    tt = mov.getCurrentFrameTime()
        #    logfile.write('%i %.3f %.3f %.3f\n' % (n, (ttt-t),tt,(ttt-t)-lt))
        # if n%(30*partnum)==0:

        if (ttt - t) >= (npulses * partnum):
            logfile.write('STIMPULSE ********** %.3f \n' % (ttt - t))
            npulses = npulses + 1
            if not test:
                stim_tracker.activate_line(1)
            # f = n
            # lt = ttt
            if 'q' in event.getKeys():
                logfile.write('Experiment Terminated !')
                exit()
    mov.stop()
    win.close()
    for i in range(20):
        time.sleep(.2)
    if not test:
        stim_tracker.activate_line(1)
    logfile.close()
    print("total time: %s" % ttt)

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Play Life movie for ECoG')
    parser.add_argument('subject', help='The subject ID')
    parser.add_argument('part', help='Which movie part [1,2,3,4]')
    parser.add_argument('-test', default='False')
    args = parser.parse_args()
    print(args)
    play_movie(args.subject, args.part, test=eval(args.test))