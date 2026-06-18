package main

import (
	"fmt"
	"go/ast"
	"go/parser"
	"go/token"
	"os"
)

const (
	IMPORT_SELECTED = 1
	IMPORT_ALL      = 2
)

var importWhiteList = map[string]int{
	"big":            IMPORT_ALL,
	"bufio":          IMPORT_ALL,
	"bytes":          IMPORT_ALL,
	"container/heap": IMPORT_ALL,
	"container/list": IMPORT_ALL,
	"fmt":            IMPORT_ALL,
	"heap":           IMPORT_ALL,
	"io":             IMPORT_SELECTED,
	"io/ioutil":      IMPORT_SELECTED,
	"ioutil":         IMPORT_SELECTED,
	"list":           IMPORT_ALL,
	"math":           IMPORT_ALL,
	"math/big":       IMPORT_ALL,
	"math/rand":      IMPORT_ALL,
	"os":             IMPORT_SELECTED,
	"rand":           IMPORT_ALL,
	"reflect":        IMPORT_SELECTED,
	"scanner":        IMPORT_ALL,
	"slices":         IMPORT_ALL,
	"sort":           IMPORT_ALL,
	"strconv":        IMPORT_ALL,
	"strings":        IMPORT_ALL,
	"sync":           IMPORT_ALL,
	"text/scanner":   IMPORT_ALL,
	"time":           IMPORT_ALL,
	"unicode":        IMPORT_ALL,
	"unicode/utf8":   IMPORT_ALL,
	"utf8":           IMPORT_ALL,
}

var callWhiteList = map[string]bool{
	"io.EOF":            true,
	"io.Reader":         true,
	"ioutil.ReadAll":    true,
	"os.Args":           true,
	"os.Exit":           true,
	"os.Stderr":         true,
	"os.Stdin":          true,
	"os.Stdout":         true,
	"reflect.DeepEqual": true,
}

func main() {
	var source string
	var forUnitTest bool

	if len(os.Args) == 2 {
		source = os.Args[1]
		forUnitTest = false
	} else if len(os.Args) == 3 {
		source = os.Args[1]
		forUnitTest = os.Args[2] == "for_unit_test"
	} else {
		fmt.Printf("usage: go_check_api <source.go> [for_run | for_unit_test]\n")
		return
	}

	if forUnitTest {
		callWhiteList["os.Exit"] = false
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

	for _, decl := range file.Decls {
		if genDecl, ok := decl.(*ast.GenDecl); ok && genDecl.Tok == token.IMPORT {
			valid = checkImportDecl(genDecl, fset) && valid
		}
	}

	ast.Inspect(file, func(node ast.Node) bool {
		if selector, ok := node.(*ast.SelectorExpr); ok {
			valid = checkValidSelector(selector, fset) && valid
		}
		return true
	})
	return
}

func checkImportDecl(import_ *ast.GenDecl, fset *token.FileSet) (valid bool) {
	valid = true
	for _, spec := range import_.Specs {
		if spec, ok := spec.(*ast.ImportSpec); ok {
			if spec.Name != nil {
				fmt.Printf("%v: Робот-проверяльщик не разрешает именованные импорты\n",
					fset.Position(spec.Name.Pos()))
				valid = false
			}
			valid = checkImportSpec(spec, fset) && valid
		}
	}
	return
}

func checkImportSpec(spec *ast.ImportSpec, fset *token.FileSet) bool {
	name := spec.Path.Value
	name = name[1 : len(name)-1]
	if importWhiteList[name] > 0 {
		return true
	}
	fmt.Printf("%v: Робот-проверяльщик не разрешает импортировать %s\n",
		fset.Position(spec.Path.Pos()), spec.Path.Value)
	return false
}

func checkValidSelector(selector *ast.SelectorExpr, fset *token.FileSet) bool {
	if ident, ok := selector.X.(*ast.Ident); ok && ident.Obj == nil {
		packageName := ident.Name
		entityName := packageName + "." + selector.Sel.Name
		how := importWhiteList[packageName]
		if how == IMPORT_ALL || (how == IMPORT_SELECTED && callWhiteList[entityName]) {
			return true
		}
		fmt.Printf("%v: Робот-проверяльщик не разрешает использовать %s\n",
			fset.Position(selector.Pos()), entityName)
		return false
	}
	return true
}
