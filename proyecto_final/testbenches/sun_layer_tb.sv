// Author: Claude (AI assistant), written for Roman (romanmg00); the design under test is Roman's.
// Self-checking bench for sun_layer. vga_out drives the real curr_x/curr_y, so the blanking and
// the wrap of curr_x are the board's. Every visible pixel of two frames is checked against a model
// written from the spec, not from the design:
//   inside  : (x-640)^2 + (y-432)^2 <= 160^2
//   stripe  : bottom half (dy >= 0) and dy % 16 < (dy / 16) % 16
//   colour  : {F, F - band, band}, band = (y - 272) / 32
// With +ppm it also writes sun_frame.ppm (frame 2, black outside the sun) to look at.
module sun_layer_tb;
    logic clk = 1'b0, rst = 1'b1;
    logic [10:0] curr_x, curr_y;
    logic        sun;
    logic [11:0] sun_color;
    logic [3:0]  pr, pg, pb;
    logic        hs, vs, t60;

    always #5 clk = ~clk;

    vga_out vga (.clk_pix(clk), .rst, .draw_r(4'd0), .draw_g(4'd0), .draw_b(4'd0),
                 .curr_x, .curr_y, .tick_60hz(t60), .pix_r(pr), .pix_g(pg), .pix_b(pb),
                 .hsync(hs), .vsync(vs));
    sun_layer dut (.clk, .curr_x, .curr_y, .sun, .sun_color);

    int errors = 0, lit = 0, frame = 0;
    int fd = 0;
    bit want_ppm;

    function automatic bit model_sun(int x, int y);
        int dx = x - 640, dy = y - 432;
        bit in_circle = (dx*dx + dy*dy <= 160*160);
        bit stripe = (dy >= 0) && ((dy % 16) < ((dy / 16) % 16));
        return in_circle && !stripe;
    endfunction

    function automatic logic [11:0] model_color(int y);
        int band = (y - 272) / 32;
        return {4'hF, 4'(15 - band), 4'(band)};
    endfunction

    // Sample in the middle of each cycle, when curr_x/curr_y and the registers are settled.
    always @(negedge clk) if (!rst && frame >= 1 && frame <= 2) begin
        automatic int x = int'(curr_x), y = int'(curr_y);
        if (x < 1280 && y < 800) begin
            automatic bit exp_sun = model_sun(x, y);
            if (sun !== exp_sun) begin
                errors++;
                if (errors <= 10) $display("FAIL frame %0d (%0d,%0d): sun=%b, expected %b", frame, x, y, sun, exp_sun);
            end else if (exp_sun && sun_color !== model_color(y)) begin
                errors++;
                if (errors <= 10) $display("FAIL frame %0d (%0d,%0d): colour %h, expected %h", frame, x, y, sun_color, model_color(y));
            end
            if (frame == 2 && exp_sun) lit++;
            if (fd != 0 && frame == 2) begin
                automatic logic [11:0] c = sun ? sun_color : 12'h000;
                $fwrite(fd, "%0d %0d %0d\n", c[11:8], c[7:4], c[3:0]);
            end
        end
    end

    initial begin
        want_ppm = $test$plusargs("ppm");
        repeat (3) @(posedge clk);
        rst = 1'b0;
        @(posedge clk);  // leave the reset's hcnt = vcnt = 0
        // Frame 0 runs from reset to the first wrap of vcnt; frames 1 and 2 are checked.
        // A new frame starts when hcnt and vcnt are both 0, seen at the middle of the cycle.
        while (frame < 3) begin
            @(negedge clk);
            if (vga.vcnt == 11'd0 && vga.hcnt == 11'd0) begin
                frame++;
                if (frame == 2 && want_ppm) begin
                    fd = $fopen("sun_frame.ppm", "w");
                    $fwrite(fd, "P3\n1280 800\n15\n");
                end
                if (frame == 3 && fd != 0) $fclose(fd);
            end
        end
        if (errors != 0) $fatal(1, "sun_layer_tb failed: %0d wrong pixels", errors);
        $display("PASS sun_layer_tb: 2 frames, %0d sun pixels per frame", lit);
        $finish;
    end
endmodule
