CXX      ?= g++
CXXFLAGS ?= -std=c++20 -O2 -Wall -Wextra
SRCS     = main.cpp Board.cpp BacktrackingSolver.cpp ConstraintPropagationSolver.cpp

all: sudoku generator stats

sudoku: $(SRCS) *.hpp
	$(CXX) $(CXXFLAGS) $(SRCS) -o sudoku

generator: generator.cpp Board.cpp *.hpp
	$(CXX) $(CXXFLAGS) generator.cpp Board.cpp -o generator

stats: stats.cpp Board.cpp BacktrackingSolver.cpp ConstraintPropagationSolver.cpp *.hpp
	$(CXX) $(CXXFLAGS) stats.cpp Board.cpp BacktrackingSolver.cpp ConstraintPropagationSolver.cpp -o stats

sudoku_O0: $(SRCS) *.hpp
	$(CXX) -std=c++20 -O0 $(SRCS) -o sudoku_O0

clean:
	rm -f sudoku generator stats sudoku_O0

.PHONY: all clean
