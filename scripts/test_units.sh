#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
mkdir -p build/tests
iverilog -g2012 -s tb_encoders -o build/tests/encoders test/tb_encoders.v src/therm_encoder.v src/fine_encoder.v src/tdc_decode.v
vvp build/tests/encoders | tee build/tests/encoders.log
iverilog -g2012 -s tb_controller -o build/tests/controller test/tb_controller.v src/tdc_controller.v src/tdc_decode.v src/fine_encoder.v
vvp build/tests/controller | tee build/tests/controller.log
