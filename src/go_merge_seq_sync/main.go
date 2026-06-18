package main

import (
	"fmt"
	"go/ast"
	"go/parser"
	"go/token"
	"os"
)

func main() {
	var source string

	if len(os.Args) == 2 {
		source = os.Args[1]
	} else {
		fmt.Printf("usage: go_merge_seq_sync <source.go>\n")
		return
	}

	fset := token.NewFileSet()

	if file, err := parser.ParseFile(fset, source, nil, 0); err == nil {
		if !check(file, fset) {
			os.Exit(1)
		}
	} else {
		fmt.Printf("Error: %v\n", err)
		os.Exit(1)
	}
}

func check(file *ast.File, fset *token.FileSet) (valid bool) {
	valid = true

	ast.Inspect(file, func(node ast.Node) bool {
		if selector, ok := node.(*ast.CallExpr); ok {
			valid = checkValidCall(selector, fset) && valid
		}
		return true
	})
	return
}

func checkValidCall(call *ast.CallExpr, fset *token.FileSet) bool {
	func_, ok := call.Fun.(*ast.Ident)
	if !ok || func_.Name != "make" {
		return true
	}
	chan_, ok := call.Args[0].(*ast.ChanType)
	if !ok {
		return true
	}
	if _, ok := chan_.Value.(*ast.ChanType); ok {
		return true
	}
	if len(call.Args) != 1 {
		fmt.Printf("%v: в этой задаче асинхронные каналы запрещены\n",
			fset.Position(call.Pos()))
		return false
	}
	return true
}
