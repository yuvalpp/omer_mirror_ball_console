// === USER PARAMETERS ===
// OMER / Phase A. Bench unit with visible mirror ball. All dimensions in mm.
// "bowl" is only a future envelope. The ball NEVER enters the tube.
// "light_carrier" now houses the small rotation drive. No moving PAR or AC.
// F6 -> export STL for ONE part. Assembly modes contain non-printable references.
// Mechanical library. Packaging envelopes can be shown without changing the parts.
show_packaging_envelopes = false;
render_mode = "assembly"; // [assembly,full,mechanism,baseplate,outer_shroud,winch_deck,spool,light_carrier,bearing_block,motor_saddle,coupler_gauge,slip_keeper,limit_rail,limit_nut,switch_mount,fit_coupon,diffuser,metal_spider,metal_rail,psu_band,rotor_top,rotor_base,rotor_hub,spin_saddle,light_assembly,light_rim,light_deck,dock_collar]
// v2.0 / User's real ball. The fan adapter itself is deferred to Phase B.
disco_ball_dia = 200;
disco_ball_weight_g = 300;
moving_head_g = 180;   // assumption, include both connections and the moving cable
fan_bowl_inner_dia = 200;
fan_bowl_depth = 60;    // unmeasured allowance for reporting ONLY
fan_mount_type = "center_stem_or_3bolt"; // metadata. No fan adapter in this phase
printer_bed_xy = 220;
lift_rpm = 20;          // loaded speed, not the 4 rpm spin motor
ball_top_gap = 26;      // dry fit, increase for actual swivel & independent safety eye
collar_clearance = 4;
ball_dia = disco_ball_dia;
include_ball = true;
psu_xyz = [84,29.5,57];  // APV-25-12 standing on long edge, dry fit only
psu_y = 59;
include_psu = true;     // light_assembly and light_deck use an external 12 V supply
// Additional selectors: light_assembly, light_rim, light_deck
open_frame = true;       // ventilated ribs, optional opal film
drive = "geared";        // [geared,N20] N20 on drum for NO-LOAD trials only
gear_w = 22;             // provisional upgrade gearmotor box, not vendor dimensions
gear_l = 43;
gear_h = 24;
gear_axis_offset = 11;
gear_shaft_d = 4;
gear_shaft_len = 8;
bowl_inner_dia = fan_bowl_inner_dia;
bowl_depth = fan_bowl_depth;
bowl_radial_gap = 2;
fan_mount_pcd = 50;
fan_mount_count = 3;
fan_mount_angle = 0;
fan_bolt_d = 4.5;       // clearance, must match approved metal interface
cable_pass_d = 12;      // grommet cutout, SELV only
light_body_dia = 70;    // rotating module plate diameter, NOT the ball size
light_height = 55;      // moving stack including both plates above shell bottom
shaft_exit_d = 18;
wall_thickness = 2.4;
tolerance = 0.275;      // PER SIDE for sliding surfaces
insert_od = 4.2;        // M3 insert pilot, use actual insert data
insert_depth = 5.5;
spool_dia = 20;         // root of dual helical grooves
line_d = 0.8;
line_pitch = 1.5;
drop_mm = 200;
preview_drop = 0;       // 0 to drop_mm
shaft_d = 5;
motor_shaft_d = 3;
motor_flat_depth = 0.5; // shaft diameter minus D height
motor_shaft_len = 8;
motor_w = 12;           // across X
motor_l = 34;           // along Y
motor_h = 12;
motor_axis_offset = 6;  // from back edge along Y
slip_bore = 5;
slip_dia = 22;
slip_len = 16;
show_slip = false;      // reserved for N20-ONLY mockup. No electrical function.
bearing_od = 16;        // 625, check fit with coupon
bearing_w = 5;
bearing_clear_d = 0.20; // diametral, for bonded bench mock-up
screw_lead = 8;         // 4-start Tr8x8, NOT M8
switch_pitch = 6.5;     // M2 holes on microswitch
switch_trip_offset = 0; // signed X from centre of hole pair to roller
strip_w = 10;           // circular LED PCB or side-bending strip
diffuser_t = 1.5;
esp_size = [51,26,12];
rs485_size = [24,17,10];
drv_size = [22,17,10];
buck_size = [24,22,12];
logic_size = [42,28,13];
quality = 96;           // use 48 for fast previews
// === DERIVED LAYOUT ===
$fn=quality;
e=0.04;
t=wall_thickness;
c=tolerance;
R=bowl_inner_dia/2-bowl_radial_gap;
br=R-t-c;
dr=86;
lr=light_body_dia/2+c;
neck=lr+t;
cap=neck+t;
rim_outer=R-t-1.5;
rim_inner=rim_outer-strip_w-2*c;
led_z=9;
leg_x=31;
leg_y=56;
axis_y=-(spool_dia+line_d)/2;
axis_h=21;                         // shaft over deck upper surface
band_h=psu_xyz[2]+8+2*t+2*c;
lite=render_mode=="light_assembly" || render_mode=="light_deck" || render_mode=="light_rim";
deck_z=max(t+light_height+15,(include_psu && !lite) ? led_z+t+2+band_h : 0);
n20=drive=="N20";
mw=n20?motor_w:gear_w;
ml=n20?motor_l:gear_l;
mh=n20?motor_h:gear_h;
ma=n20?motor_axis_offset:gear_axis_offset;
ms=n20?motor_shaft_d:gear_shaft_d;
msl=n20?motor_shaft_len:gear_shaft_len;
rot_top=t+light_height;
spin_bottom=rot_top-2-motor_h;
floor_z=deck_z+t;
axis_z=floor_z+axis_h;
base_z=floor_z+41;
overall=base_z+t+2+1;              // 2 metal and 1 gasket allowance
slope=1.6;
rpost=R-8.5;
line_x=16;
track=10.2;
flange=2.6;
flange_r=spool_dia/2+4;
cr=spool_dia/2;
turns=drop_mm/(PI*(spool_dia+line_d));
stroke=turns*screw_lead;
home_x=46;
end_x=home_x+stroke;
sw_y=axis_y-16;
slip_left=-36-(show_slip ? slip_len : 0);
cp_right=slip_left-2;
cp_left=cp_right-16;
motor_face=cp_left-1;
mx=motor_face-mw/2;
my=axis_y-ma+ml/2;
ring_angles=[60,120,240,300];
board_list=[[0,53,esp_size],[-48,40,rs485_size],[51,33,drv_size],
            [-46,-47,buck_size],[46,-47,buck_size],[0,-51,logic_size]];
assert(t>=2.4 && c>0 && 2*R<=printer_bed_xy && R<=109,"wall or bed envelope");
collar_h=ball_top_gap-collar_clearance;
assert(collar_clearance>=3 && collar_h>=18 && collar_h<=55,"check collar and hanging hardware");
assert(lift_rpm>0 && disco_ball_weight_g>0 && moving_head_g>0);
echo("Example motor N m, drop seconds, phase-B mount metadata",2*((disco_ball_weight_g+moving_head_g)*0.00981+0.4)*(spool_dia+line_d)/1500,60*turns/lift_rpm,fan_mount_type);
assert(br>rpost+5.2 && R>=96,"revise rim, bosses and deck for this bowl");
assert(fan_mount_pcd/2+fan_bolt_d/2<33 && fan_mount_pcd/2>cable_pass_d/2+5,"redesign hub land");
assert(shaft_exit_d<40 && light_body_dia>=66 && cap+9<rim_inner,"carrier envelope");
assert(!include_psu || (psu_y-psu_xyz[1]/2-t-c>neck+1 && norm([psu_xyz[0]/2,psu_y+psu_xyz[1]/2])<br-3),"move PSU or revise carrier");
assert(light_height>=motor_h+43 && ball_top_gap>20,"rotation stack");
assert(n20 || !show_slip,"slip option requires N20 mockup");
assert(mh<=25 && (mw/2+t+c+abs(mx))<br && msl>3 && msl<=9,"upgrade envelope");
for(i=[0:fan_mount_count-1])let(a=fan_mount_angle+i*360/fan_mount_count)
    assert(norm([fan_mount_pcd*cos(a)/2,fan_mount_pcd*sin(a)/2+24])>4+fan_bolt_d/2+t,"clock hub away from safety line");
assert(line_pitch>line_d && (turns+2.5)*line_pitch<=track,"insufficient turns incl. 2 dead wraps");
assert(flange_r<axis_h-2 && cr>=8.5 && line_d<=1.1,"drum or guide interference");
assert(end_x<=72 && stroke>=18 && abs(switch_trip_offset)<=2,"resize limit rail / switch positions");
assert(abs(mx)+mw/2<dr && motor_shaft_len>3 && motor_shaft_len<=9,"revise motor and coupling");
assert(slip_bore>=shaft_d && slip_dia<=29 && bearing_w<=5.5,"check shaft stack");
assert(preview_drop>=0 && preview_drop<=drop_mm,"drop outside stroke");
assert(insert_depth<7 && insert_od<5,"resize bosses for inserts");
echo("OD, depth incl. metal + pad, excess below bowl",2*R,overall,max(0,overall-bowl_depth));
echo("groove turns used, Tr8 stroke, 4rpm seconds",turns,stroke,turns*15);
if(overall>bowl_depth) echo("ATTENTION: depth exceeds estimate, check exposure");
module box(x,y,z,w,d,h){translate([x-w/2,y-d/2,z])cube([w,d,h]);}
module hole(x,y,z,d,h){translate([x,y,z])cylinder(d=d,h=h,$fn=36);}
module slot(x,y,z,w,d,h){
    hull() for(s=[-1,1])hole(x+s*max(0,w-d)/2,y+s*max(0,d-w)/2,z,min(w,d),h);
}
module ring(ro,ri,h,z=0){
    difference(){translate([0,0,z])cylinder(r=ro,h=h);
        translate([0,0,z-e])cylinder(r=ri,h=h+2*e);}
}
module along_x(x,y,z,d,l){translate([x,y,z])rotate([0,90,0])cylinder(d=d,h=l,$fn=56);}
module legs(){for(x=[-leg_x,leg_x],y=[-leg_y,leg_y])translate([x,y,0])children();}
module rim_posts(){for(a=ring_angles)rotate([0,0,a])translate([rpost,0,0])children();}
module hub_holes(h){
    for(i=[0:fan_mount_count-1])rotate([0,0,fan_mount_angle+i*360/fan_mount_count])
        hole(fan_mount_pcd/2,0,-e,fan_bolt_d,h+2*e);
    hole(0,0,-e,cable_pass_d,h+2*e);
    hole(0,-24,-e,8,h+2*e); // independent arrest lanyard, verify hub pattern
}
module spider(h=2,plastic=false){
    difference(){
        union(){
            cylinder(r=34,h=h);
            for(a=[-1,1],b=[-1,1])hull(){
                hole(a*leg_x,b*leg_y,0,14,h);
                hole(a*10,b*18,0,15,h);}
            if(plastic){
                ring(br,br-9,h);
                for(a=ring_angles) rotate([0,0,a])box((br+40)/2,0,0,br-36,12,h);
                rim_posts() cylinder(r=5.3,h=h);
            }
        }
        legs() hole(0,0,-e,plastic?8+2*c:4.4,h+2*e);
        hub_holes(h);
        if(plastic)rim_posts()hole(0,0,-e,3.5,h+2*e);
    }
}
module baseplate(){spider(t,true);}
module led_lug(){
    // Tapered gusset grows from wall for rim insert
    hull(){
        translate([R-t+0.4-rpost,0,base_z-15])cylinder(d=2,h=1);
        translate([0,0,base_z-8])cylinder(r=5.3,h=1);
    }
    hull(){
        box(R-t+0.3-rpost,0,base_z-8,1.2,10,8);
        hole(0,0,base_z-8,10.6,8);
    }
}
module outer_wall(){
    // Separate ribs overlap the lips. No tangential zero-width connections.
    if(open_frame){
        ring(R,R-t,15);
        ring(R,R-t,17,base_z-17);
        for(a=[0:15:345])rotate([0,0,a-2.4])
            rotate_extrude(angle=4.8,$fn=quality)
                translate([R-t,14])square([t,base_z-30]);
    } else ring(R,R-t,base_z);
}
module shroud(){
    difference(){
        union(){
            outer_wall();
            // lower face, stepped diffuser seat and aluminium LED board back
            ring(rim_inner,cap+c,t);
            ring(rim_inner,rim_inner-t,led_z+t);
            ring(R,rim_outer,led_z+t);
            ring(R,rim_inner-t, t,led_z);
            translate([0,0,t-e])difference(){
                cylinder(r=cap+c+t,h=t+e);
                translate([0,0,-e])cylinder(r1=cap+c+e,r2=neck+c,h=t+3*e);
            }
            ring(cap+c+t,neck+c,2.8,2*t-e);
            rim_posts()led_lug();
        }
        // Recess for flush opal annulus
        ring(rim_outer+1.1,rim_inner-1.1,diffuser_t+c+e,-e);
        rim_posts()hole(0,0,base_z-insert_depth,insert_od,insert_depth+e);
        hole(0,(rim_inner+rim_outer)/2,led_z-e,6,t+2*e);
        if(!open_frame)for(a=[0:12:348])
            rotate([0,0,a+1.1])translate([R-t-2,0,base_z-31])rotate([0,90,0])
                slot(0,0,0,18,5,t+4);
        for(a=[0:15:345])rotate([0,0,a]) slot((cap+rim_inner)/2,0,-e,14,3.6,t+2*e);
    }
}
module carrier(){
    difference(){
        union(){
            ring(cap,shaft_exit_d/2,t);
            translate([0,0,t-e])difference(){
                cylinder(r1=cap,r2=neck,h=t+e);
                translate([0,0,-e])cylinder(r=lr,h=t+3*e);
            }
            ring(neck,lr,light_height-t+e,2*t-e);
        }
        for(a=[0:30:330]) rotate([0,0,a])
            translate([lr-1,0,2*t+6])box(t/2+1,0,0,t+3,10,light_height-t-14);
        rotor_posts()hole(0,0,-e,3.5,t+2*e);
    }
}
module rail(){
    difference(){
        box(0,0,0,12,126,2);
        for(y=[-leg_y,leg_y])hole(0,y,-e,4.4,2+2*e);
        for(y=[-15,15])hole(0,axis_y+y,-e,3.5,2+2*e);
    }
}
module rim_legs(){for(a=[37,143,217,323])rotate([0,0,a])translate([78,0,0])children();}
module light_rim(){
    assert(rim_inner>82.8,"check rim mounting holes");
    difference(){
        union(){
            ring(R,rim_outer,led_z+t);
            ring(rim_inner,rim_inner-t,led_z+t);
            ring(R,rim_inner-t,t,led_z);
            ring(cap+c+t,cap+c,t);
            translate([0,0,t-e])difference(){
                cylinder(r=cap+c+t,h=t+e);
                translate([0,0,-e])cylinder(r1=cap+c+e,r2=neck+c,h=t+3*e);
            }
            for(a=[37,143,217,323])rotate([0,0,a])
                box((rim_inner+cap)/2,0,0,rim_inner-cap-1.6,10,t);
        }
        rim_legs()hole(0,0,-e,3.5,t+2*e);
        ring(rim_outer+1.1,rim_inner-1.1,diffuser_t+c+e,-e);
        hole(0,(rim_inner+rim_outer)/2,led_z-e,6,t+2*e);
    }
}
module deck_holes(){
    if(lite)rim_legs()hole(0,0,-e,3.5,t+2*e);
    legs()hole(0,0,-e,4.5,t+2*e);
    for(x=[-leg_x,leg_x],y=[-15,15])hole(x,axis_y+y,-e,3.5,t+2*e);
    for(x=[-line_x,line_x])slot(x,0,-e,9,5,t+2*e);
    hole(0,20,-e,32,t+2*e); // coiled LV service lead
    hole(0,-24,-e,8,t+2*e);
    for(s=[-1,1])hole(mx,my+s*12,-e,3.5,t+2*e);
    if(show_slip)for(s=[-1,1])hole(slip_left+slip_len/2,axis_y+s*16,-e,3.5,t+2*e);
    // Two holes for an independent dock switch on an adjustable metal flag
    for(y=[7,14])hole(20,y,-e,2.4,t+2*e);
    for(x=[40,76])hole(x,axis_y,-e,3.5,t+2*e);
    for(x=[home_x,end_x])for(s=[-1,1])
        slot(x-switch_trip_offset+s*switch_pitch/2,sw_y,-e,4.5,2.4,t+2*e);
    for(b=board_list)for(s=[-1,1])for(u=[-1,1])
        slot(b[0]+u*b[2][0]*0.26,b[1]+s*(b[2][1]/2+2.1),-e,4.4,2.2,t+2*e);
    for(s=[-1,1]){
        if(s>0)slot(s*66,14,-e,15,11,t+2*e);
        slot(s*45,11,-e,11,12,t+2*e);
        slot(s*15,-23,-e,10,15,t+2*e);
        slot(s*13,74,-e,16,6,t+2*e);
        slot(s*13,-74,-e,16,6,t+2*e);
    }
}
module deck(){
    difference(){
        union(){
            cylinder(r=dr,h=t);
            for(b=board_list)for(s=[-1,1])for(u=[-1,1])
                box(b[0]+u*(b[2][0]/2-4+(lite?0.33*s:0)),b[1]+s*(b[2][1]/2-3),t-e,6,5,5+e);
        }
        deck_holes();
    }
}
module bearing_block(){
    h=axis_h-2;
    difference(){
        union(){
            box(0,0,0,10,38,4);
            box(0,0,0,8,21,h);
            along_x(-4,0,h,21,8);
        }
        along_x(-5,0,h,12.6,10);
        along_x(4-bearing_w-c,0,h,bearing_od+bearing_clear_d,bearing_w+c+e);
        for(y=[-15,15])hole(0,y,-e,3.5,4+2*e);
    }
}
module motor_saddle(motor_w=mw,motor_l=ml,motor_h=mh){
    h=axis_h-motor_h/2;
    difference(){
        union(){
            box(0,0,0,motor_w+2*c+2*t,motor_l,h+motor_h/2);
            box(0,0,0,motor_w+2*c+2*t,motor_l,4);
        }
        box(0,0,h,motor_w+2*c,motor_l+2*e,motor_h+e);
        for(s=[-1,1]){
            hole(0,s*12,-e,3.5,h+2*e);
            hole(0,s*12,h-3,6.6,4);
            box(0,s*6,h-5,motor_w+2*c+2*t+2*e,4,2.5);
        }
        along_x(0,axis_y-my,axis_h,14,motor_w);
    }
}
module keeper(){
    difference(){
        union(){
            box(0,0,0,10,40,4);
            box(0,0,3,10,slip_dia+6,axis_h-3);
        }
        along_x(-6,0,axis_h,slip_dia+2*c,12);
        for(s=[-1,1]){
            hole(0,s*16,-e,3.5,axis_h+2*e);
            box(0,s*7,5,12,4,2.5);
        }
    }
}
module d_bore(h){
    intersection(){
        cylinder(d=motor_shaft_d+2*c,h=h,$fn=48);
        translate([-5,-5,-e])cube([10,5+motor_shaft_d/2-motor_flat_depth+c,h+2*e]);
    }
}
module gauge(){
    // Alignment proof only. Use a metal clamp coupler under load.
    difference(){
        cylinder(d=13,h=16,$fn=64);
        translate([0,0,-e])d_bore(8.5+e);
        hole(0,0,8.45,shaft_d+2*c,8);
        for(z=[4,12])along_x(0,0,z,3.4,8);
    }
}
module limit_rail(){
    // M3 countersunk screws below key. Key slides along X.
    difference(){
        box(0,0,0,43,14,axis_h-7);
        box(0,0,axis_h-11,46,5+2*c,5);
        for(x=[-18,18]){
            hole(x,0,-e,3.5,axis_h);
            translate([x,0,axis_h-13])cylinder(r1=1.75,r2=3.5,h=2.1);
        }
    }
}
module limit_nut(){
    // Envelope for machined Tr8x8 nut with antirotation key and cam.
    // Smooth pilot for fit testing. Not a printed screw thread.
    difference(){
        union(){
            box(0,0,4,10,14,14);
            box(0,0,0.5,8,5,5);
            hull(){
                box(0,-6,9,10,3,5);
                box(0,-12,9,4,1.5,5);
            }
        }
        along_x(-6,0,11,8+2*c,12);
    }
}
module switch_mount(){
    difference(){
        box(0,0,0,14,8,axis_h-3);
        for(s=[-1,1])hole(s*switch_pitch/2,0,-e,2.4,axis_h);
    }
}

// Local Z = finished shaft X. Same handed single-layer grooves pay both lines
// out at the same rate. The continuous surface has two closed end faces.
module grooved_core(){
    n=max(40,round(quality*0.67));
    rows=ceil(track/line_pitch*6);
    step=(track+2*e)/rows;
    pts=[for(j=[0:rows],i=[0:n-1])let(z=j*step-e,
        phase=((z/line_pitch-i/n+3)%1),
        r=cr+0.55*abs(2*phase-1)) [r*cos(360*i/n),r*sin(360*i/n),z]];
    faces=concat([[for(i=[0:n-1])i]],
        [for(j=[0:rows-1],i=[0:n-1])each
            let(a=j*n+i,b=j*n+(i+1)%n) [[a,a+n,b+n],[a,b+n,b]]],
        [[for(i=[n-1:-1:0])rows*n+i]]);
    polyhedron(pts,faces,convexity=10);
}
module spool(){
    half=line_x+track/2+flange;
    translate([0,0,half])difference(){
        union(){
            translate([0,0,-line_x+track/2+flange-e])cylinder(r=8.7,h=2*(line_x-track/2-flange+e));
            for(k=[-line_x,line_x]){
                translate([0,0,k-track/2])grooved_core();
                for(z=[k-track/2-flange,k+track/2])
                    translate([0,0,z])cylinder(r=flange_r,h=flange);
            }
        }
        hole(0,0,-half-e,shaft_d+2*c,2*half+2*e);
        for(k=[-line_x,line_x])
            hole(cr+1.65,0,k-track/2-flange-e,1.6,flange+2*e);
        // DIN 562 M3 square nut slides from -X. Short M3 grub screw from +Y.
        box(-4.5,5.65,-3,15,2.35,6);
        rotate([-90,0,0])cylinder(d=3.5,h=12,$fn=32);
    }
}
module coupon(){
    difference(){
        box(0,0,0,56,24,7);
        hole(-16,0,-e,bearing_od+bearing_clear_d,8);
        hole(0,0,-e,shaft_d+2*c,8);
        translate([9,0,-e])d_bore(8);
        hole(20,0,7-insert_depth,insert_od,insert_depth+e);
    }
}
module diffuser(){ring(rim_outer+1.1-c,rim_inner-1.1+c,diffuser_t);}
module at_shaft(x){translate([x,axis_y,axis_z])rotate([0,90,0])children();}
// Dry-fit templates. The PSU has a factory case, these are not AC enclosures.
module psu_band(){
    w=psu_xyz[1]+2*c+2*t;
    // Width along X in assembly, print on the broad rectangular side
    translate([0,0,6])rotate([0,90,0])difference(){
        box(0,0,0,12,w,band_h);
        box(0,0,t,14,w-2*t,band_h-2*t);
        hole(0,leg_y-psu_y,band_h-t-e,4.5,t+2*e);
    }
}
module supply(){
    if(include_psu && !lite){
        color("#867c70")for(s=[-1,1])
            translate([s*leg_x,psu_y,deck_z-band_h])rotate([0,-90,0])
            translate([0,0,-6])psu_band();
        if(show_packaging_envelopes)
            color("#ece7d9")box(0,psu_y,deck_z-band_h+t+c,psu_xyz[0],psu_xyz[1],psu_xyz[2]);
    }
}
module rotor_posts(){for(a=[45:90:315])rotate([0,0,a])translate([29,0,0])children();}
module hub_bolts(){for(a=[0,120,240])rotate([0,0,a])translate([14,0,0])children();}
module rotor_plate(upper){
    difference(){
        cylinder(d=light_body_dia,h=2);
        rotor_posts()hole(0,0,-e,3.5,3);
        if(upper){
            for(s=[-1,1])hole(s*line_x,0,-e,4.5,3);
            hole(0,-24,-e,4.5,3);
            for(s=[-1,1])for(y=[3,19])slot(s*(motor_w/2+t+2),y,-e,2.4,5,3);
        } else {
            hole(0,0,-e,12,3);
            hub_bolts()hole(0,0,-e,3.4,3);
        }
    }
}
module rotor_hub(){
    // Machined metal bearing cartridge concept. Axial ratings must be checked.
    difference(){
        union(){cylinder(d=35,h=3);cylinder(d=22,h=16);}
        hole(0,0,-e,12,17);
        for(z=[-e,16-bearing_w-c]) hole(0,0,z,bearing_od+bearing_clear_d,bearing_w+c+e);
        hub_bolts()hole(0,0,-e,3.4,4);
    }
}
module spin_saddle(){
    // Inverted U, print upside down then invert under the top plate.
    difference(){
        box(0,0,0,motor_w+2*c+2*t,motor_l+2*c+2*t,6);
        box(0,0,-e,motor_w+2*c,motor_l+2*c,7);
    }
}
// Lightweight non-rotating fairing. Shares carrier holes. Keep mirrors clear.
// Printed with flange on bed. Load path stays in metal, secure trim separately.
module dock_collar(){
    h=collar_h;
    difference(){
        union(){
            ring(36,23,t);
            translate([0,0,t-e])difference(){
                cylinder(r1=36,r2=24,h=h-t+e);
                translate([0,0,-e])cylinder(r1=36-t-0.6,r2=24-t-0.6,h=h-t+3*e);
            }
        }
        rotor_posts()hole(0,0,-e,3.5,t+2*e);
        for(a=[0:45:315])rotate([0,0,a])translate([16,0,(h+t)/2])
            rotate([0,90,0])slot(0,0,0,h-t-6,11,27);
    }
}
module mirror_globe(){
    // Facets are schematic. Sphere and eyes are supplied hardware.
    translate([0,0,-ball_top_gap-ball_dia/2]){
        color("#94adb7")sphere(d=ball_dia,$fn=48);
        if($preview)for(i=[-6:6])for(j=[0:23])let(a=i*12,b=j*15)
            rotate([0,0,b])rotate([0,90-a,0])
                color((i+j)%3==0?"#d8e6ea":(i+2*j)%3==0?"#758d9f":"#adbdc8")
                box(0,0,ball_dia/2-0.3,ball_dia*0.098,ball_dia*0.122*cos(a),0.55);
    }
}
module lower_head(){
    translate([0,0,-preview_drop]){
        color("Ivory")carrier();
        color("#c5d9db")rotate([180,0,0])dock_collar();
        color("#577181"){
            translate([0,0,t])rotor_plate(false);
            translate([0,0,rot_top-2])rotor_plate(true);
            translate([0,0,t+2])rotor_hub();
            rotor_posts()hole(0,0,t+2,6,light_height-4);
        }
        color("Silver")hole(0,0,-ball_top_gap,shaft_d,ball_top_gap+spin_bottom-9);
        color("#cf8839"){
            hole(0,0,t+18,11,5);
            translate([0,0,spin_bottom-17])rotate([180,0,0])translate([0,0,-16])gauge();
            hole(0,0,-13,14,10);
        }
        color("#2c5669")box(0,motor_l/2-motor_axis_offset,spin_bottom,motor_w,motor_l,motor_h);
        color("#587c86")translate([0,motor_l/2-motor_axis_offset,rot_top-8])spin_saddle();
        color("Silver")hole(0,0,spin_bottom-motor_shaft_len,motor_shaft_d,motor_shaft_len);
        if(include_ball)mirror_globe();
    }
    color("DarkSlateGray")for(x=[-line_x,line_x])
        hole(x,0,rot_top-preview_drop,line_d,axis_z-rot_top+preview_drop);
    color("#BF6546")hole(0,-24,rot_top-preview_drop,1.5,overall-rot_top+preview_drop);
}
module machine(){
    color("SlateGray")legs()hole(0,0,floor_z+2,8,base_z+t-floor_z-2);
    color("#75939b")for(s=[-1,1]){
        translate([s*leg_x,0,floor_z])rail();
        translate([s*leg_x,axis_y,floor_z+2])rotate([0,0,s<0?180:0])bearing_block();
    }
    color("Silver")for(s=[-1,1])at_shaft(s*(leg_x+4-bearing_w/2)-bearing_w/2)
        ring(bearing_od/2,shaft_d/2,bearing_w);
    color("#213038")along_x(cp_right-7,axis_y,axis_z,shaft_d,36-cp_right+7);
    color("DarkSlateGray")along_x(36,axis_y,axis_z,8,46);
    color("#e4a237")at_shaft(-line_x-track/2-flange)spool();
    color("#e2a235")at_shaft(cp_left)if(n20)gauge();else ring(6.5,shaft_d/2,16);
    color("#527e8b")translate([mx,my,floor_z])motor_saddle();
    color("#465562")box(mx,my,axis_z-mh/2,mw,ml,mh);
    color("Silver")along_x(motor_face,axis_y,axis_z,ms,msl);
    if(show_slip){
        color("#6a97a5")translate([slip_left+slip_len/2,axis_y,floor_z])keeper();
        color("#394353")at_shaft(slip_left)ring(slip_dia/2,slip_bore/2,slip_len);
    }
    color("#7f969c")translate([58,axis_y,floor_z])limit_rail();
    color("DarkOrange")translate([home_x+stroke*preview_drop/drop_mm,axis_y,axis_z-11])limit_nut();
    for(x=[home_x,end_x]){
        color("#78959f")translate([x-switch_trip_offset,sw_y,floor_z])switch_mount();
        color("#323644")box(x-switch_trip_offset,sw_y,axis_z-3,12.8,5.8,6.5);
        color("Tomato")hole(x,sw_y+4,axis_z-1,2.5,3);
    }
    if(show_packaging_envelopes)
        color("#1b8776")for(b=board_list)box(b[0],b[1],floor_z+5,b[2][0],b[2][1],b[2][2]);
    // Envelope for an independent spring lead, not a winding on the lift drum
    color("#965733")translate([0,20,rot_top-preview_drop])
        linear_extrude(height=floor_z+25-rot_top+preview_drop,twist=360*9,slices=216,convexity=20)
            translate([9,0])circle(d=3,$fn=12);
}
module assembly(cut=true){
    color("#e2e8e9")difference(){
        if(lite)light_rim();else shroud();
        if(cut)translate([-R-1,-R-1,-1])cube([2*R+2,R+1,base_z+2]);}
    color("#efe7c9")diffuser();
    if(show_packaging_envelopes)color("#fabe42")ring(rim_outer-c,rim_inner+c,1.5,led_z-1.5);
    color("#89a6b2")translate([0,0,deck_z])deck();
    if(!lite)color("#acc4cb")translate([0,0,base_z])baseplate();
    if(lite)color("#78919b")rim_legs()hole(0,0,t,5,deck_z-t);
    color("SlateGray")translate([0,0,base_z+t])spider();
    supply();
    machine();
    lower_head();
}
if(render_mode=="assembly")assembly();
else if(render_mode=="full" || render_mode=="light_assembly")assembly(false);
else if(render_mode=="dock_collar")dock_collar();
else if(render_mode=="light_deck")deck();
else if(render_mode=="light_rim")light_rim();
else if(render_mode=="mechanism"){machine();translate([0,0,deck_z])color("#94adbc")deck();}
else if(render_mode=="psu_band")psu_band();
else if(render_mode=="rotor_top")rotor_plate(true);
else if(render_mode=="rotor_base")rotor_plate(false);
else if(render_mode=="rotor_hub")rotor_hub();
else if(render_mode=="spin_saddle")spin_saddle();
else if(render_mode=="baseplate")baseplate();
else if(render_mode=="outer_shroud")shroud();
else if(render_mode=="winch_deck")deck();
else if(render_mode=="spool")spool();
else if(render_mode=="light_carrier")carrier();
else if(render_mode=="bearing_block")bearing_block();
else if(render_mode=="motor_saddle")motor_saddle();
else if(render_mode=="coupler_gauge")gauge();
else if(render_mode=="slip_keeper")keeper();
else if(render_mode=="limit_rail")limit_rail();
else if(render_mode=="limit_nut")limit_nut();
else if(render_mode=="switch_mount")switch_mount();
else if(render_mode=="fit_coupon")coupon();
else if(render_mode=="diffuser")diffuser();
else if(render_mode=="metal_spider")spider();
else if(render_mode=="metal_rail")rail();
else assert(false,"Unknown render_mode");
