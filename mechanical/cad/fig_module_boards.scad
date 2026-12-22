// The two boards, each seen from the panel (the frame's x and y): the CV board
// on the left, the power board on the right. Solid: what stands on the face
// toward the panel. Outlined: what stands on the rear face. Drawn from the
// same lists the DRC and pcb-geometry.echo use.
include <module.scad>
use <lib/annot.scad>
figure = true;
$k = 1.2;
Z = 0.2;                       // drawing convention: layers stacked for the orthographic camera
DX = W + 22;                   // drawing convention: the power board's offset on the sheet

module r2(a, b) { translate(a) square(b - a); }
module fill(c) { color(c) translate([0, 0, 2 * Z]) linear_extrude(0.05) children(); }
module outline(c) { color(c) translate([0, 0, 3 * Z]) linear_extrude(0.05) difference() { offset(r = 0.25) children(); children(); } }
module tag(p, s, sz = 1.5) label([p[0], p[1], 4 * Z], s, size = sz);
module link_2d() { r2(link_at - [lk_w, lk_l] / 2 - [lk_ins, lk_ins], link_at + [lk_w, lk_l] / 2 + [lk_ins, lk_ins]); }

// ---- CV board
color(C_PCB) linear_extrude(Z) cv_board_2d();
color([0.8, 0.8, 0.8, 0.5]) translate([0, 0, -Z]) linear_extrude(0.05) square([W, H]);   // the panel behind, for scale
for (j = jacks) { let(r = jack_body_rect(j[1])) fill(C_BLACK) r2(r[1], r[2]);
                  fill("Gold") for (i = [0 : 2]) translate([ju(j[1], jack_pins[i]), j[1][1]]) square([jack_pads[i][1], jack_pads[i][0]], center = true);
                  tag(j[1] + [0, jack_body_w / 2 + 1.4], j[0], 1.2); }
for (i = [0 : 2]) { fill(C_METAL) r2(pots[i] + [-pot_body[2] / 2, pot_body[0]], pots[i] + [pot_body[2] / 2, pot_body[1]]);
                    tag(pots[i] + [0, pot_body[0] - 1.6], layout_pots[i], 1.2); }
fill("Gold") link_2d();
tag(link_at + [0, -lk_l / 2 - 2.6], "J-LINK", 1.2);
// Rear face, outlined: SW-BW, and how far up the power board reaches behind.
outline("DarkOrange") r2(sw_rect[1], sw_rect[2]);
tag(sw_bw_at, "SW-BW (rear)", 1.1);
outline(C_PCB2) r2([b_x0, jb_y0], [b_x1, pb_y1]);
tag([b_x0 + 9, pb_y1 + 1.2], "the power board, behind, up to here", 1.1);
// Below the CV board: what it ends above, outlined.
outline("DimGray") r2(tog - tog_body / 2, tog + tog_body / 2);
tag([cx, tog[1]], "SW-POWER (below)", 1.1);
outline("DimGray") r2(ec - fl / 2, ec + fl / 2);
tag(ec, "NE8FAV (below)", 1.3);
tag([cx, -6], str("CV BOARD - ", b_x1 - b_x0, " x ", b_y1 - jb_y0, ", ", jb_d, " behind the panel"), 1.5);
tag([cx, -9], "solid: front face - outlined: rear face");

// ---- power board
translate([DX, 0, 0]) {
    color(C_PCB2) linear_extrude(Z) power_board_2d();
    color([0.8, 0.8, 0.8, 0.5]) translate([0, 0, -Z]) linear_extrude(0.05) square([W, H]);
    fill(C_EC) r2(ec - fl / 2, ec + fl / 2);
    tag(ec, "J-UMBILICAL (NE8FAV)");
    fill("Gold") link_2d();
    tag(link_at + [0, lk_l / 2 + 2.0], "J-LINK", 1.2);
    for (s = panel_standoff_at) { fill(C_METAL) translate(s) circle(d = standoff_af / cos(30), $fn = 6); tag(s + [0, 4.6], "to the panel", 1.1); }
    fill(C_NYLON) r2(hdr_rect[1], hdr_rect[2]);
    tag(hdr + [0, -led_header[1] / 2 - 1.4], "J-LED-PANEL", 1.1);
    tag(hdr + [-led_header_pitch / 2, 0], "1", 0.9);
    for (t = tall_front) { fill(C_CAP) if (t[2] == "can") translate([t[0], t[1]]) circle(d = t[3]); else r2([t[0], t[1]] - [t[3], t[4]] / 2, [t[0], t[1]] + [t[3], t[4]] / 2);
                           tag([t[0], t[1]], t[6], 1.0); }
    fill("Gold") for (q = conv_pins) translate(conv_at + q) circle(d = 2 * conv_pin_d);
    fill("Gold") for (q = sw_pads_at) translate(q) circle(d = sw_pads_pad_d);
    tag(sw_pads_at[1] + [0, 2.2], "W-SW", 1.0);
    outline("Green") translate(led) circle(d = led_nut_d, $fn = 6);
    outline("Green") r2([led[0] - led_wire_d, hdr[1] + led_header[1] / 2], [led[0] + led_wire_d, led[1] - led_nut_d / 2]);
    tag(led + [0, led_nut_d / 2 + 1.2], "LED-PANEL (panel)", 1.1);
    outline(C_PCB) r2([b_x0, jb_y0], [b_x1, b_y1]);
    tag([b_x1 - 10, jb_y0 + 1.4], "the CV board, in front, from here up", 1.1);
    // Rear face, outlined.
    outline("Red") r2(pw - [power_w, power_l] / 2, pw + [power_w, power_l] / 2);
    tag(pw + [0, power_l / 2 + 1.5], "J-PWR-EURO (rear)");
    tag(pw + [0, -power_l / 2 + 1.5], "-12 V");
    outline("DarkOrange") r2([pw[0] + power_socket_w / 2 - power_ribbon_w, b_y0], pw + [power_socket_w / 2, power_socket_l / 2]);
    outline("SteelBlue") r2(conv_rect[1], conv_rect[2]);
    tag(conv_at, "U-ISO (rear)", 1.5);
    tag(conv_at + [0, 8.4], "1 2 6: in, Remote", 1.0);
    tag(conv_at + [0, -8.4], "3 4 5: out", 1.0);
    for (t = tall_rear) { outline("Blue") if (t[2] == "can") translate([t[0], t[1]]) circle(d = t[3]); else r2([t[0], t[1]] - [t[3], t[4]] / 2, [t[0], t[1]] + [t[3], t[4]] / 2);
                          tag([t[0], t[1]], t[6], 1.0); }
    outline("DimGray") r2(tog - tog_body / 2, tog + tog_body / 2);
    tag(tog + [0, -tog_body[1] / 2 - 1.5], "SW-POWER lugs, in front");
    tag([cx, -6], str("POWER BOARD - ", b_x1 - b_x0, " x ", pb_y1 - b_y0, ", ", mb_d, " behind the panel"), 1.5);
    tag([cx, -9], "solid: front face - outlined: rear face; orange: ribbon");
}
label([DX / 2 + cx, H + 6, 1], "THE MODULE'S TWO BOARDS, seen from the panel - mm, panel frame", size = 2.0);
