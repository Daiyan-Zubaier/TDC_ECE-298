`timescale 1ns/1ps
module tb_encoders;
    reg [15:0] therm;
    wire [3:0] mc, fc;
    wire mo, mb, fo, fb;
    wire [3:0] raw;
    wire invalid;
    tdc_decode decoder(therm,raw,invalid);
    therm_encoder med(therm, mc, mo, mb);
    fine_encoder fin(therm[8:0], fc, fo, fb);
    integer p,i,n,m,bm,bf;
    initial begin
        for(p=0;p<65536;p=p+1) begin
            therm=p; #1; n=0;m=0;bm=0;bf=0;
            for(i=0;i<16;i=i+1) n=n+((p>>i)&1);
            for(i=0;i<15;i=i+1) if(!((p>>i)&1)&&((p>>(i+1))&1)) bm=1;
            for(i=0;i<9;i=i+1) if(!((p>>i)&1)) m=m+1;
            for(i=0;i<8;i=i+1) if(((p>>i)&1)&&!((p>>(i+1))&1)) bf=1;
            if(raw !== (n&15) || invalid !== ((n==16)||(bm!=0))) $fatal(1,"raw medium pattern %h",therm);
            if(mc !== (n&15) || mo !== (n==16) || mb !== (bm!=0)) $fatal(1,"medium pattern %h",therm);
            if(fc !== m || fo !== (m==9) || fb !== (bf!=0)) $fatal(1,"fine pattern %h",therm[8:0]);
        end
        $display("PASS: exhaustive 16-bit medium and 9-bit fine encoders"); $finish;
    end
endmodule
