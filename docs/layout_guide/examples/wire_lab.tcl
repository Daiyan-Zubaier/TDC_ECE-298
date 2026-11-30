# Run from a new practice directory, never over your own layout.
if {[file exists wire_lab.mag]} {error "wire_lab.mag exists; open it or choose a new practice directory"}
load wire_lab
box values 0um 0um 4um 1um
paint metal1
box values 3um 0um 4um 4um
paint metal2
# The overlap of Metal1 and Metal2 is NOT a connection until a via exists.
box values 3.3um 0.3um 3.7um 0.7um
paint via1
box values 0um 0um 0.5um 1um
label TEST_LEFT west metal1
port make 1
box values 3um 3.5um 4um 4um
label TEST_TOP north metal2
port make 2
save wire_lab
select top cell
expand
view
drc check
drc catchup
puts "Wire lab saved. Two ports share one net. This is a geometry exercise, not a transistor circuit."
