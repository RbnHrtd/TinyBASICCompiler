# TinyBASICCompiler
A simple Tiny BASIC to C transpiler written in Python
## Usage/Examples

To compile Tiny BASIC to C you can use the build script which automatically compiles it to C and then generates a binary.

```
./build.sh examples/fib.tbs
./program.out
```

Additionally, the `-o` flag can be used to specify a file path.

```
./build.sh -o ~/Downloads/out examples/fib.tbs
~/Downloads/out
```

It can also be used directly via python, requiring both an input and output file. This output file can then be compiled using gcc or any other C compiler.

```
python3 tbs_compiler.py examples/fizzbuzz.tbs out.c
gcc out.c -o program
./program
```
