// stats.cpp — bulmaca basina arama dugumu sayilarini yazan yardimci program.
// Kullanim: ./stats <dosya> <N>  -> her satir: bt_dugum cp_dugum
#include <fstream>
#include <iostream>
#include <string>

#include "BacktrackingSolver.hpp"
#include "Board.hpp"
#include "ConstraintPropagationSolver.hpp"

int main(int argc, char** argv) {
    if (argc < 3) {
        std::cerr << "kullanim: " << argv[0] << " <dosya> <N>\n";
        return 1;
    }
    std::ifstream in(argv[1]);
    const int n = std::stoi(argv[2]);
    std::string line;
    int k = 0;
    while (k < n && std::getline(in, line)) {
        Board a = Board::fromString(line), b = a;
        BacktrackingSolver bt;
        ConstraintPropagationSolver cp;
        bt.solve(a);
        cp.solve(b);
        std::cout << bt.nodes() << ' ' << cp.nodes() << '\n';
        ++k;
    }
    return 0;
}
