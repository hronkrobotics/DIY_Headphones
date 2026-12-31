"""Every size in one place, in mm.

Cup frame: x to the front, y up, z away from the head. z = 0 is the plane where the cushion's magnet band sits.
Lines marked MEASURE come from shop drawings and photos. Check them on the real part before you print.
"""
# --- bought parts ---------------------------------------------------------------------------------
# Oval cushion with magnets, a common spare part: a foam ring with a plastic basket behind it that plugs into the cup
CU_A, CU_B, CU_N = 40.0, 50.0, 2.5            # half width, half height, squareness (2 = ellipse)
CU_T, CU_BOSS = 21.5, 2.3                     # MEASURE foam thickness, step from the fabric to the magnet band
CU_IN = (18.4, 29.2)                          # half size of the opening
CU_FLANGE = (35.4, 45.4)                      # MEASURE plastic flange around the magnet band
BAND_OUT, BAND_IN = (30.5, 40.8), (25.5, 35.8)   # MEASURE magnet band
BK_TOP, BK_END, BK_D = (23.4, 33.6), (19.8, 30.0), 11.2  # MEASURE basket at the band, at its floor, depth
# 50 mm driver
DR_D, DR_FRAME, DR_MESH_D, DR_PROUD = 50.0, 7.7, 46.0, 2.6   # MEASURE frame, its depth, front mesh, how far the mesh stands out
DR_MAG_D, DR_MAG = 30.0, 3.9                  # MEASURE magnet cap
# XY-LA02 Bluetooth board, MAX97220 amplifier, charger, battery gauge, battery
BT_W, BT_H, BT_T = 42.5, 72.3, 1.6
AMP = (22.0, 18.5, 1.6)                       # MEASURE
CHG = (12.0, 16.0, 1.2)                       # MEASURE
GAUGE = (9.2, 4.6, 1.0)
BAT = (60.0, 36.0, 7.0)                       # 2000 mAh cell with protection
# 12 mm metal buttons (from the seller's drawing) and power switch
BTN_HEAD, BTN_HOLE, BTN_LEN, BTN_NUT, BTN_THREAD = 13.8, 12.2, 13.7, 13.8, 8.2   # head, hole, depth behind the panel with its plug, nut across flats, length of the thread
SW_HEAD, SW_LEN, SW_NUT = 13.7, 24.5, 14.0    # MEASURE
AUX_HOLE, AUX_LEN = 6.2, 14.0                 # MEASURE
# cables: one silicone wire, four of them in a braided sleeve, and the plugs (width, thickness, length when plugged in)
WIRE, CABLE = 1.2, 3.2
PLUG4, PLUG2, PLUGM = (10.2, 5.0, 15.0), (6.2, 5.0, 15.0), (5.4, 3.8, 11.5)       # MEASURE PH 2.0 with 4 pins, with 2 pins, small 1.25 mm with 2 pins
XH_UP = 9.8                                   # height of an XH plug in its socket
AB = (35.6, 22.9, 1.6)                        # perfboard with the amplifier, 14 x 9 holes
# --- cup ------------------------------------------------------------------------------------------
A, B, N = 42.0, 52.0, 2.5                     # outside: the cushion's own outline plus 2 mm all round
WALL = 1.8
Z_LIP = -CU_BOSS                              # the rim that surrounds the cushion's magnet band
PLATE = 3.2                                   # baffle: from the magnet band to here. The shell starts here
Z_SIDE, Z_TOP, Z_FACE = 8.0, 46.0, 40.3       # end of the straight side, virtual top of the dome, flat face
FACE_T, FACE_RIM = 2.0, 1.4                   # face plate thickness, shell rim around it
PROUD = 0.4                                   # the face plate stands out of the rim by this much, so that in a fall the plate hits the floor and not the thin rim
MAG, MAG_HOLE = (5.0, 2.0), (5.3, 4.8)        # round magnets that hold the cushion. Pockets for them on the side of the cushion: hole, circle inside its three crush ribs
MAG_IN, MAG_BACK = 1.95, 1.4                  # depth of the straight part of a pocket, and the small hole behind it: lets the air out, and a paper clip pushes a magnet out again
MAG_LOW = round(MAG_IN+(MAG_HOLE[0]-MAG[0])/2-MAG[1], 2)      # a magnet ends this much below the surface
WELL_GAP, WELL_T = 1.0, 1.6                   # air around the basket, wall of the well
Z_MESH = BK_D + .8                            # front mesh of the driver
Z_SEAT = Z_MESH + DR_PROUD                    # driver frame rests here
Z_MAG = Z_SEAT + DR_FRAME + DR_MAG            # back of the magnet
DR_Y = 1.0                                    # driver centre above the cup centre
Z_PCB = Z_MAG + .5 + 7.8                      # component side of the Bluetooth board, its parts point to the driver
Z_BTN = 20.0                                  # height of buttons, switch and sockets
BTN_DEG = 21.0                                # step between two buttons
PIN_Y, PIN_Z = 43.0, 16.0                     # middle of the hinge ball
BALL, PAD, FLOOR = 6.7, 1.2, 3.1              # radius of the ball, thickness of the soft pads around it, wall behind them
SOCK_X, SOCK_W, SOCK_H = 10.6, 16.0, 5.4      # screws of the hinge, half width and half height of its two halves
SPACER, SPACER_Z = (6.0, 8.0, 5.0), 3.2        # M3 spacers with a stud (Wuerth 971060354), they hold the outer half of the hinge on its posts: length of the hex body, of the stud, width across the flats; their seat, from the middle of the ball
RING_Z = 6.25                                 # seat of the rubber rings in the inner half, from the middle of the ball. The screws M3 x 8 then reach 2.6 to 3 mm into the spacers, and their thread is 3 mm deep
HINGE = (-2.0, 28.0)                          # the arm can lean this far, degrees, measured in the cup
SCREWS = (62, 118, 204, 232, 308, 336)        # baffle screws, degrees around the cup
TIE = {'R': 232, 'L': 308}                    # the cable of the headband is tied to the rib of this screw post
INS = 4.1                                     # hole for an M3 heat-set insert
# --- headband -------------------------------------------------------------------------------------
# Two strips of spring steel lie in the soft edges of the mesh. On a head, the whole band is one round arc
STEEL, STEEL_E = (8.0, 0.8), 193000.0         # hard stainless spring steel, sold as a strip 1 m long: width, thickness, stiffness
BEND_R = 72.0                                 # both strips are bent to this radius with the printed roller tool. On a head they open to about the arc of the arms
FREE, GRIP = 54.0, 15.5                       # half the free length of a strip, length of each end in its shoulder
ARC_R = 110.0                                 # shoulders and arms follow this larger arc
REST_E = 66.0                                 # how far the arms are pulled out in the pictures: length of the arc between hole and hinge
GAP, LEAN = 89.1, 4.5                         # between the cushions when nobody wears it, and how far the arms lean in there (degrees). Both follow from fit.py
RAIL_Y, RAIL = 18.0, (10.8, 5.0)              # the soft edges of the mesh, 36 mm apart: width, thickness. The shoulders end with the same outline
IN = 0.5                                      # the steel lies this much outside the middle of the edge, below it is room for two wires
SLOT = (8.3, 1.0, 1.4)                        # hollow in the soft edge: width and height for the steel, height for the wires
KEY, NOTCH = (56.1, 58.5), (3.0, 2.0)         # the ears of a shoulder's lid sit in notches of the steel: from, to; width and depth of a notch
ARM_D, ARM_F, ARM_ID = 9.6, 8.4, 4.4          # printed arm: round with two flat sides, hole for the cable
NECK = 14.0                                   # the arm is straight from the ball to here, then it follows the arc
SLIDE = .18                                   # air around the arm in the shoulder
SLIM = .17                                    # the part of the arm that slides is slimmer by this much on each side, or it jams in a rough print
END, OPEN = 68.0, 52.3                        # length of a shoulder, length of its hole for the arm
MESH_T, SAG, SOLID = 1.6, 5.0, 6.0                        # soft mesh between the edges, it hangs this much lower in the middle, closed piece at each end
SEAL = (.6, 1.6)                              # step in the rim of the shell for 1 mm foam tape: depth, distance from the outside
# --- head (average, small = 5th, large = 95th percentile) -----------------------------------------
DRAWN = (148, 134)                            # the head this band is drawn for: width at the ears, ear to top of head. MEASURE your own
HEADS = {'small': (128, 118), 'average': (145, 130), 'large': (160, 145)}   # width at the ears, ear to top of head
CU_WORN = 5.0                                 # the foam gives by this much
