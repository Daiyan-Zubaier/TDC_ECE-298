#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
mkdir -p build/tests
"${IVERILOG:-iverilog}" -g2012 -s tb_encoders -o build/tests/encoders \
    test/tb_encoders.v src/therm_encoder.v src/fine_encoder.v src/tdc_decode.v
"${VVP:-vvp}" build/tests/encoders | tee build/tests/encoders.log
"${IVERILOG:-iverilog}" -g2012 -s tb_controller -o build/tests/controller \
    test/tb_controller.v src/tdc_controller.v src/tdc_decode.v src/therm_encoder.v src/fine_encoder.v
"${VVP:-vvp}" build/tests/controller | tee build/tests/controller.log
"${PYTHON:-python3}" -m unittest discover -s test -p test_export.py -v
"${PYTHON:-python3}" -m unittest discover -s test -p test_extracted.py -v
