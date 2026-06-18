#!/bin/bash

BIN="$(pwd)/bin"
LIBS="$(pwd)/libs"
TASKS="$(pwd)/tasks"
WORKDIR="$(pwd)/tmp"
SAFELIST="$LIBS/safe-apis.lst"
WARNS="-Werror=pointer-arith"
CWARNS="-Werror=implicit-function-declaration -Werror=int-conversion"
GCC_FLAGS="-std=c99 $WARNS $CWARNS -g"
GXX_FLAGS="-std=c++17 $WARNS -g"
LD_FLAGS="-lm"
VGFLAGS="--leak-check=full -q"
BAR='=========='
BAR="$BAR$BAR$BAR$BAR$BAR$BAR$BAR$BAR"
MAX_OUT_MB=25
ULIMIT_MEM=1000000

export GOCACHE="$(pwd)/gocache"

die() {
  echo $@
  exit 2
}

main() {
  mkdir -p "$GOCACHE" || die "Can't create $GOCACHE"
  [[ -e "$WORKDIR/$1" ]] || die "file $WORKDIR/$1 is not found"
  cd "$WORKDIR" || die "Can't change dir to '$WORKDIR'"

  check_utf16 "$1"
  VARIANT="$2"

  SUCCESS_COUNT=0
  FAILED_COUNT=0
  for TEST in $(tests_for "$1"); do
    echo "$(date): Выполняется тест $TEST..."
    TEST_ARGS=($(tr ':' ' ' <<< "$TEST"))
    TEST=${TEST_ARGS[0]}
    unset TEST_ARGS[0]

    if "$TEST" "$1" "${TEST_ARGS[@]}" >stdout.tmp 2>&1; then
      SUCCESS_COUNT=$((SUCCESS_COUNT + 1))
      [[ -e message.tmp ]] && cat message.tmp
    else
      FAILED_COUNT=$((FAILED_COUNT + 1))

      if [[ -e aborted.tmp ]]; then
        cat aborted.tmp
        safe_cat stdout.tmp
        tests_report
        return 1
      fi

      echo "$(date):" Тест '"'$TEST'"' не прошёл:
      safe_cat stdout.tmp
    fi

    rm -rf *.tmp
  done
  tests_report
  if [ "$FAILED_COUNT" -ne 0 ]; then
    exit 1
  fi
}


stop_after_first_failed_test() {
  if [[ "$FAILED_COUNT" -gt 0 ]]; then
    echo "Первый тест не прошёл, остальные можно не запускать" > aborted.tmp
    return 1
  fi
}


check_utf16() {
  if file "$1" | grep -q "Little-endian UTF-16"; then
    iconv -f 'UTF-16LE' -t 'UTF-8' "$1" > utf8.tmp || die "iconv"
    mv utf8.tmp "$1"
  fi
}


safe_cat() {
  # iconv нужен для того, чтобы удалить некорректные
  # UTF-8-последовательности, из-за них скрипт checker.py падает
  cat "$1" | head -c 10000 | iconv -f 'utf-8' -t 'utf-8' -c
}


tests_report() {
  echo "$(date):" Автотесты выполнены: \
    "$SUCCESS_COUNT" успешно, "$FAILED_COUNT" неудачно.
}


externals() {
  nm object.o | awk '$1 == "U" { print $2 }'
}


c_safe_apis() {
  gcc -c -o object.o "$1"
  [[ -e object.o ]] || return 1

  UNSAFES=0
  for API in $(externals); do
    if ! grep -F -q "$API" <(sed 's|\s*#.*||' "$SAFELIST"); then
      echo "А зачем Вам понадобилось вызывать ${API}() в задаче $1?"
      DEMANGLED="$(c++filt "$API")"
      if [[ "$API" != "$DEMANGLED" ]]; then
        echo "  ($API — это $DEMANGLED в C++)"
      fi
      UNSAFES=$((UNSAFES + 1))
    fi
  done > aborted.tmp

  [[ -s aborted.tmp ]] || rm -f aborted.tmp
  rm -f object.o

  if [[ -e aborted.tmp ]]; then
    cat aborted.tmp >> ../UNSAFE-APIS.lst
  fi

  if [[ "$UNSAFES" -ne 0 ]]; then
    return 1
  fi
}


exported() {
  nm object.o | awk '$2 ~ /[TB]/ { print $3 }'
}


c_redunand_externals() {
  gcc -c -Werror=unused-function -Werror=unused-variable -o object.o "$1"
  [[ -e object.o ]] || return 1


  EXTERNALS=0
  for NAME in $(exported); do
    if ! grep -F -q "$NAME" <(sed 's|,|\n|g' <<< "$2"); then
      echo "• ${NAME} — избыточное экспортируемое имя. Добавьте перед"
      echo "  определением ключевое слово static или вовсе его удалите."
      EXTERNALS=$((EXTERNALS + 1))
    fi
  done > aborted.tmp

  [[ -s aborted.tmp ]] || rm -f aborted.tmp
  rm -f object.o

  if [[ "$EXTERNALS" -ne 0 ]]; then
    return 1
  fi

}


make_exe() {
  EXE="$(basename "$1" .c)"

  gcc $GCC_FLAGS -o "$EXE" "$1" $LD_FLAGS
  [[ -e "$EXE" ]] || return 1
  execstack -c "$EXE"
}


prepare_includes() {
  sed 's/^\s*\(.*\S\)\s*$/\1/' "$1" \
    | awk '/^#include\s*"\S*"$/ { gsub(/"/, "", $2); print $2; }' \
    | while read INC; do
        LIBINC="$LIBS/$INC"
        if [[ -e "$LIBINC" ]]; then
          cp "$LIBINC" .
        else
          echo "Для включения стандартных библиотечных файлов рекомендуется"
          echo "использовать угловые скобки:"
          echo "#include <$INC>"
          echo "вместо"
          echo "#include \"$INC\""
          echo "Это не ошибка, просто так не принято"
        fi
      done
}


gcc_compile() {
  prepare_includes "$1" || return 1
  if [[ "$2" = "c" ]]; then
    GCC_LINE=(gcc $GCC_FLAGS -o output.bin "$1" -c)
  else
    GCC_LINE=(gcc $GCC_FLAGS -o output.bin "$1" $LD_FLAGS)
  fi
  if "${GCC_LINE[@]}" && [[ -e output.bin ]]; then
    rm -f output.bin
  else
    (
      echo Компиляция выполнилась с ошибками
      echo Команда запуска компилятора:
      echo "${GCC_LINE[@]}"
      echo Ошибки компиляции:
    ) > aborted.tmp
    return 1
  fi

  if grep -q '#pragma' "$1"; then
    echo Прагмы компилятора в решениях не допускаются > aborted.tmp
    rm -rf attach
    return 1
  fi
}

tests_for() {
  tests_for_ads_1mod "$1"
  tests_for_ads_2mod "$1"
  tests_for_ads_3mod "$1"
  tests_for_ib "$1"
  tests_for_dm_1mod "$1"
  tests_for_dm_2mod "$1"
  tests_for_dm_3mod "$1"
  tests_for_cc_ofp "$1"
  tests_for_fp_tins "$1"
}

tests_for_ads_1mod() {
  # Комментарии "## TEST" обязательны, по ним грепаются имена тестов
  case "$1" in
    'main.c')           ## TEST
      echo "
        unknown_file:return
      "
      ;;
    'Baltaeva_Madina_lab3_iu9-22b.docx')           ## TEST
      echo "
        unknown_file:return
      "
      ;;
    'dummy.c')          ## TEST
      echo "
        gcc_compile
        c_safe_apis
      "
      ;;
    'polynom.c')        ## TEST
      echo "
        gcc_compile
        c_safe_apis
        gen_and_run::tiny,small,small,small,big,big,big
      "
      ;;
    'polinom.c')        ## TEST
      missnamed_tests_for 'polynom.c'
      ;;
    'polynom (1).c')    ## TEST
      missnamed_tests_for 'polynom.c'
      ;;
    'Polynom.c')        ## TEST
      missnamed_tests_for 'polynom.c'
      ;;
    'polynom.c.c')      ## TEST
      missnamed_tests_for 'polynom.c'
      ;;
    'Polindrom.c')      ## TEST
      missnamed_tests_for 'polynom.c'
      ;;
    'polynom')          ## TEST
      echo "
        unknown_file:return
      "
      ;;
    'mulmod.c')         ## TEST
      echo "
        gcc_compile
        c_safe_apis
        gen_and_run::c1,small,small,mid,mid,big,big,c2
        style_check
      "
      ;;
    'Mulmod.c')         ## TEST
      missnamed_tests_for 'mulmod.c'
      ;;
    'mulmod(+).c')      ## TEST
      missnamed_tests_for 'mulmod.c'
      ;;
    'mulmod (2).c')     ## TEST
      missnamed_tests_for 'mulmod.c'
      ;;
    'mulmod')           ## TEST
      missnamed_tests_for 'mulmod.c'
      ;;
    'fibsys.c')         ## TEST
      echo "
        gcc_compile
        c_safe_apis
        gen_and_run::q0,q1,q2,q3,q4,x,x,x,x,x,x,x
        style_check
      "
      ;;
    'fisbys.c')         ## TEST
      missnamed_tests_for 'fibsys.c'
      ;;
    'fibsys (1).c')     ## TEST
      missnamed_tests_for 'fibsys.c'
      ;;
    'maxk.c')           ## TEST
      echo "
        gcc_compile
        c_safe_apis
        gen_and_run::small,small,small,mid,mid,big,big
        style_check
      "
      ;;
    'maxk-1.c')         ## TEST
      missnamed_tests_for 'maxk.c'
      ;;
    'maxk(+).c')        ## TEST
      missnamed_tests_for 'maxk.c'
      ;;
    'intersect.c')      ## TEST
      echo "
        gcc_compile
        c_safe_apis
        gen_and_run::zAB,zA,zA,zB,zB,AB,AB,AB,AB,AB,AB
        gen_and_run::uAB,uA,uA,uB,uB,AB,AB,AB,AB,AB,AB
        style_check
      "
      ;;
    'intersect2.c')     ## TEST
      missnamed_tests_for 'intersect.c'
      ;;
    'intersect_old.c')  ## TEST
      missnamed_tests_for 'intersect.c'
      ;;
    'interset.c')       ## TEST
      missnamed_tests_for 'intersect.c'
      ;;
    'permut.c')         ## TEST
      echo "
        gcc_compile
        c_safe_apis
        gen_and_run::3,5,y-u,y,n-u,n,x,x,x,x,x,x
        gen_and_run::3,5,y-u,y,n-u,n,x,x,x,x,x,x
        gen_and_run::3,5,y-u,y,n-u,n,x,x,x,x,x,x
        gen_and_run::3,5,y-u,y,n-u,n,x,x,x,x,x,x
        style_check
      "
      ;;
    'primediv.c')       ## TEST
      echo "
        gcc_compile
        c_safe_apis
        gen_and_run::small,min,max,qmax,p,c,p,c,p,c,x
        style_check
      "
      ;;
    'primediv (1).c')   ## TEST
      missnamed_tests_for 'primediv.c'
      ;;
    'saddlepoint.c')    ## TEST
      echo "
        gcc_compile
        c_safe_apis
        gen_and_run::42,none,one,one+,onebig,row,col,x,x
        style_check
      "
      ;;
    'seddlepoint.c')    ## TEST
      missnamed_tests_for 'saddlepoint.c'
      ;;
    'saddlepoint(+).c') ## TEST
      missnamed_tests_for 'saddlepoint.c'
      ;;
    'saddlepoint (1).c')## TEST
      missnamed_tests_for 'saddlepoint.c'
      ;;
    'saddlepoint(1).c') ## TEST
      missnamed_tests_for 'saddlepoint.c'
      ;;
    'saddlepoint (3).c')## TEST
      missnamed_tests_for 'saddlepoint.c'
      ;;
    'revarray.c')       ## TEST
      echo "
        gcc_compile:c
        c_safe_apis
        call_external_function:revarray
        c_redunand_externals:revarray
        style_check
      "
      ;;
    'revarray(+).c')    ## TEST
      missnamed_tests_for 'revarray.c'
      ;;
    'maxarray.c')       ## TEST
      echo "
        gcc_compile:c
        c_safe_apis
        call_external_function:maxarray
      "
      ;;
    'binsearch.c')      ## TEST
      echo "
        gcc_compile:c
        c_safe_apis
        call_external_function:binsearch
        c_redunand_externals:binsearch
      "
      ;;
    'binseacrh.c')      ## TEST
      missnamed_tests_for 'binsearch.c'
      ;;
    'binsearch.c.docx') ## TEST
      echo "
        unknown_file:return
      "
      ;;
    'peak.c')           ## TEST
      echo "
        gcc_compile:c
        c_safe_apis
        call_external_function:peak
        c_redunand_externals:peak
        style_check
      "
      ;;
    'peak(+).c')        ## TEST
      missnamed_tests_for 'peak.c'
      ;;
    'peak (1).c')       ## TEST
      missnamed_tests_for 'peak.c'
      ;;
    'concat.c')         ## TEST
      echo "
        gcc_compile
        c_safe_apis
        call_external_function:concat
        gen_and_run::x,x,x,x,z,big,big
      "
      ;;
    'wcount.c')         ## TEST
      echo "
        gcc_compile
        c_safe_apis
        call_external_function:wcount
        gen_and_run::x,x,x,x,x,x
        style_check
      "
      ;;
    'count.c')          ## TEST
      missnamed_tests_for 'wcount.c'
      ;;
    'fibstr.c')         ## TEST
      echo "
        gcc_compile
        c_safe_apis
        call_external_function:fibstr
        demo_run:fibstr:c1,c2,c3,c5,c7,c10,x,x,x
      "
      ;;
    'strdiff.c')        ## TEST
      echo "
        gcc_compile:c
        c_safe_apis
        call_external_function:strdiff
        c_redunand_externals:strdiff
        style_check
      "
      ;;
    'frame.c')          ## TEST
      echo "
        gcc_compile
        c_safe_apis
        frame_test
        style_check
      "
      ;;
    'searchlist.c')     ## TEST
      echo "
        gcc_compile:c
        c_safe_apis
        call_external_function:searchlist
        style_check
        redudand_brackets
      "
      ;;
    '2024-ads/m1-exam.c') ## TEST
      tests_for "2024-ads/m1-exam-$VARIANT.c"
      ;;
    '2024-ads/m1-exam-z1.c') ## TEST
      echo "
        gcc_compile
        c_safe_apis
        gen_and_run:bin-gcd:1,1,2,2,1-5,1-5,1-5,5-7,5-7,5-7,5-7
        gen_and_run:bin-gcd:10-20,10-20,10-20,10-20,10-20
        gen_and_run:bin-gcd:1-10,10-20,30-40,90-100,150-200,1-200
        gen_and_run:bin-gcd:1-10,10-20,30-40,90-100,150-200,1-200
        gen_and_run:bin-gcd:x,x,x,x,x,x,x,x,x,x,x,x
      "
      ;;
    '2024-ads/m1-exam-z2.c') ## TEST
      echo "
        gcc_compile
        c_safe_apis
        gen_and_run:fib-inc:10-15,10-15,10-15,10-15,1,1,1,2,2,2,2
        gen_and_run:fib-inc:i10-15,i10-15,i10-15,i10-15,i1,i2,i3,i4,i5
        gen_and_run:fib-inc:1-10,10-20,30-40,90-100,150-200,1-200
        gen_and_run:fib-inc:1-10,x,x,x,x,x,x,x,x,x,x,x,x
      "
      ;;
    '2024-ads/m1-exam-z3.c') ## TEST
      echo "
        gcc_compile
        c_safe_apis
        gen_and_run:intercal:task,i10,i10,s10,s10,10,100,1000,x,x,x,x
        style_check
        redudand_brackets
      "
      ;;
    '2024-ads/m1-exam-z4.c') ## TEST
      echo "
        gcc_compile:c
        c_safe_apis
        gen_and_call:base64_decode:task
        gen_and_call:base64_decode:a7
        gen_and_call:base64_decode:a8
        gen_and_call:base64_decode:a9
        gen_and_call:base64_decode:a50
        gen_and_call:base64_decode:a51
        gen_and_call:base64_decode:a52
        gen_and_call:base64_decode:7
        gen_and_call:base64_decode:8
        gen_and_call:base64_decode:9
        gen_and_call:base64_decode:50
        gen_and_call:base64_decode:51
        gen_and_call:base64_decode:52
        gen_and_call:base64_decode:x
        gen_and_call:base64_decode:x
        gen_and_call:base64_decode:x
        gen_and_call:base64_decode:x
        gen_and_call:base64_decode:x
        gen_and_call:base64_decode:x
        gen_and_call:base64_decode:x
        style_check
        redudand_brackets
      "
      ;;
    '2024-ads/m1-exam-z5.c') ## TEST
      echo "
        gcc_compile:c
        c_safe_apis
        gen_and_call:base64_encode:task,a7,a8,a9,a50,a51,a52,7,8,9
        gen_and_call:base64_encode:50,51,52,x,x,x,x,x,x,x,x,x,x
        style_check
        redudand_brackets
      "
      ;;
    '2024-ads/m1-exam-z6.c') ## TEST
      echo "
        gcc_compile
        c_safe_apis
        gen_and_run:sort-romans:task,10,20,30,100,1000,x,x,x,x,x,x
        style_check
        redudand_brackets
      "
      ;;
    '2024-ads/m1-exam-z7.c') ## TEST
      echo "
        gcc_compile:c
        c_safe_apis
        gen_and_call:longest-word:+10,+20,+30,+30,+30,+40,+50
        gen_and_call:longest-word:+10,-10,-100,-1,-0,+1,+2,+3
        gen_and_call:longest-word:+10,20,20,20,+x,+x,+x,-x,-x,-x,x,x,x
        gen_and_call:longest-word:+10,+c10,+c20,+c30,+c30,+c30,+c40,+c50
        gen_and_call:longest-word:+10,+c10,-c10,-c100,-c1,-c0,+c1,+c2,+c3
        gen_and_call:longest-word:+10,+c10,c20,c20,c20,+c,+c,+c,-c,-c,c,c,c,c
        style_check
        redudand_brackets
      "
      ;;
    '2024-ads/m1-exam-z8.c') ## TEST
      echo "
        gcc_compile:c
        c_safe_apis
        gen_and_call:longest-word:+10,+20,+30,+30,+30,+40,+50
        gen_and_call:longest-word:+10,-10,-100,-1,-0,+1,+2,+3
        gen_and_call:longest-word:+10,20,20,20,+x,+x,+x,-x,-x,-x,x,x,x
        gen_and_call:longest-word:+10,+c10,+c20,+c30,+c30,+c30,+c40,+c50
        gen_and_call:longest-word:+10,+c10,-c10,-c100,-c1,-c0,+c1,+c2,+c3
        gen_and_call:longest-word:+10,+c10,c20,c20,c20,+c,+c,+c,-c,-c,c,c,c,c
        style_check
        redudand_brackets
      "
      ;;
    '2025/ads/m1-defence.c') ## TEST
      tests_for "2025/ads/m1-defence-$VARIANT.c"
      ;;
    '2025/ads/m1-defence-z1.c') ## TEST
      echo "
        gcc_compile
        c_safe_apis
        gen_and_run:bin-gcd:1,1,2,2,1-5,1-5,1-5,5-7,5-7,5-7,5-7
        gen_and_run:bin-gcd:10-20,10-20,10-20,10-20,10-20
        gen_and_run:bin-gcd:1-10,10-20,30-40,90-100,150-200,1-200
        gen_and_run:bin-gcd:1-10,10-20,30-40,90-100,150-200,1-200
        gen_and_run:bin-gcd:x,x,x,x,x,x,x,x,x,x,x,x
      "
      ;;
    '2025/ads/m1-defence-z2.c') ## TEST
      echo "
        gcc_compile
        c_safe_apis
        gen_and_run:fib-inc:10-15,i10-15,i10-15,10-15,1,i1,2,i2,x,x
        stop_after_first_failed_test
        gen_and_run:fib-inc:10-15,10-15,10-15,10-15,1,1,1,2,2,2,2
        gen_and_run:fib-inc:i10-15,i10-15,i10-15,i10-15,i1,i2,i3,i4,i5
        gen_and_run:fib-inc:1-10,10-20,30-40,90-100,150-200,1-200
        gen_and_run:fib-inc:1-10,x,x,x,x,x,x,x,x,x,x,x,x
      "
      ;;
    '2025/ads/m1-defence-z3.c') ## TEST
      echo "
        gcc_compile
        c_safe_apis
        gen_and_run:intercal:task,i10,i10,s10,s10,10,100,1000,x,x,x,x
        style_check
        redudand_brackets
      "
      ;;
    '2025/ads/m1-defence-z4.c') ## TEST
      echo "
        gcc_compile:c
        c_safe_apis
        gen_and_call:base64_decode:task
        gen_and_call:base64_decode:a7
        gen_and_call:base64_decode:a8
        gen_and_call:base64_decode:a9
        gen_and_call:base64_decode:a50
        gen_and_call:base64_decode:a51
        gen_and_call:base64_decode:a52
        gen_and_call:base64_decode:7
        gen_and_call:base64_decode:8
        gen_and_call:base64_decode:9
        gen_and_call:base64_decode:50
        gen_and_call:base64_decode:51
        gen_and_call:base64_decode:52
        gen_and_call:base64_decode:x
        gen_and_call:base64_decode:x
        gen_and_call:base64_decode:x
        gen_and_call:base64_decode:x
        gen_and_call:base64_decode:x
        gen_and_call:base64_decode:x
        gen_and_call:base64_decode:x
        style_check
        redudand_brackets
      "
      ;;
    '2025/ads/m1-defence-z5.c') ## TEST
      echo "
        gcc_compile:c
        c_safe_apis
        gen_and_call:base64_encode:task,a7,a8,a9,a50,a51,a52,7,8,9
        gen_and_call:base64_encode:50,51,52,x,x,x,x,x,x,x,x,x,x
        style_check
        redudand_brackets
      "
      ;;
    '2025/ads/m1-defence-z6.c') ## TEST
      echo "
        gcc_compile
        c_safe_apis
        gen_and_run:sort-romans:task,10,20,30,100,1000,x,x,x,x,x,x
        style_check
        redudand_brackets
      "
      ;;
    '2025/ads/m1-defence-z7.c') ## TEST
      echo "
        gcc_compile:c
        c_safe_apis
        gen_and_call:longest-word:+10,+20,+30,+30,+30,+40,+50
        gen_and_call:longest-word:+10,-10,-100,-1,-0,+1,+2,+3
        gen_and_call:longest-word:+10,20,20,20,+x,+x,+x,-x,-x,-x,x,x,x
        gen_and_call:longest-word:+10,+c10,+c20,+c30,+c30,+c30,+c40,+c50
        gen_and_call:longest-word:+10,+c10,-c10,-c100,-c1,-c0,+c1,+c2,+c3
        gen_and_call:longest-word:+10,+c10,c20,c20,c20,+c,+c,+c,-c,-c,c,c,c,c
        style_check
        redudand_brackets
      "
      ;;
    '2025/ads/m1-defence-z8.c') ## TEST
      echo "
        gcc_compile:c
        c_safe_apis
        gen_and_call:longest-word:+10,+20,+30,+30,+30,+40,+50
        gen_and_call:longest-word:+10,-10,-100,-1,-0,+1,+2,+3
        gen_and_call:longest-word:+10,20,20,20,+x,+x,+x,-x,-x,-x,x,x,x
        gen_and_call:longest-word:+10,+c10,+c20,+c30,+c30,+c30,+c40,+c50
        gen_and_call:longest-word:+10,+c10,-c10,-c100,-c1,-c0,+c1,+c2,+c3
        gen_and_call:longest-word:+10,+c10,c20,c20,c20,+c,+c,+c,-c,-c,c,c,c,c
        style_check
        redudand_brackets
      "
      ;;
  esac
}

tests_for_ads_2mod() {
  # Комментарии "## TEST" обязательны, по ним грепаются имена тестов
  case "$1" in
    'superstr.c')       ## TEST
      echo "
        gcc_compile
        c_safe_apis
        gen_and_run::=1,=2,/2,=5,/5,=7,/7,/8,/9,/10,/10,/10
        style_check
      "
      ;;
    '!superstr.c')      ## TEST
      missnamed_tests_for 'superstr.c'
      ;;
    'superstring.c')    ## TEST
      missnamed_tests_for 'superstr.c'
      ;;
    'power2.c')         ## TEST
      echo "
        gcc_compile
        c_safe_apis
        gen_and_run::1,5,10,15,20,21,22,23,24,x,x,x,x
      "
      ;;
    'bubblesort.c')     ## TEST
      echo "
        gcc_compile:c
        c_safe_apis
        call_external_function:bubblesort
        c_redunand_externals:bubblesort
        style_check
      "
      ;;
    'shellsort.c')      ## TEST
      echo "
        gcc_compile:c
        c_safe_apis
        call_external_function:shellsort
        c_redunand_externals:shellsort
        style_check
      "
      ;;
    'shellsort.exe')    ## TEST
      echo "
        unknown_file:return
      "
      ;;
    'shellsort .c')     ## TEST
      missnamed_tests_for 'shellsort.c'
      ;;
    'shellsort(1).c')   ## TEST
      missnamed_tests_for 'shellsort.c'
      ;;
    'csort.c')          ## TEST
      echo "
        gcc_compile:c
        c_safe_apis
        c_redunand_externals:main,csort
        call_external_function:csort
        gen_and_run::task,1,2,3,5,10,20,x,x,x,x,x
        style_check
      "
      ;;
    # Начинается на кириллическую «с»
    'сsort.c')          ## TEST
      missnamed_tests_for 'csort.c'
      ;;
    'csort (1).c')      ## TEST
      missnamed_tests_for 'csort.c'
      ;;
    'hsort.c')          ## TEST
      echo "
        gcc_compile:c
        c_safe_apis
        call_external_function:hsort
        gen_and_run:hsort:1,5,10,100,5/2,50/20,99/30,x,x,x,x
      "
      ;;
    'heapsort.c')       ## TEST
      echo "
        gcc_compile:c
        c_safe_apis
        call_external_function:hsort
        gen_and_run:hsort:1,5,10,100,5/2,50/20,99/30,x,x,x,x
        style_check
      "
      ;;
    'heapsort.c(1).txt')## TEST
      echo "
        unknown_file:return
      "
      ;;
    'mergesort.c')      ## TEST
      echo "
        gcc_compile
        c_safe_apis
        gen_and_run::o1,o2,o3,o4,o5,o6,o7,o8,o9,o10,o11,o12
        gen_and_run::f1,f2,f3,f4,f5,f6,f7,f8,f9,f10,f11,f12
        gen_and_run::s1,s2,s3,s4,s5,s6,s7,s8,s9,s10,s11,s12
        gen_and_run::s1,s10,s100,s200,b200,b1000,b10000,x
        gen_and_run::b100000,x,x,x,x
        style_check
      "
      ;;
    'mergesort.docx')   ## TEST
      echo "
        unknown_file:return
      "
      ;;
    'mergesort.c.docx') ## TEST
      echo "
        unknown_file:return
      "
      ;;
    'quicksort.c')      ## TEST
      echo "
        gcc_compile
        c_safe_apis
        gen_and_run::1,10,100/1,100/17,1000,r1000,R1000,c1000,x,x,x
        style_check
      "
      ;;
    'dsort.c')          ## TEST
      echo "
        gcc_compile
        c_safe_apis
        gen_and_run::xz,as,zs,xs,am,zm,xm,ab,zb,xb,a6,z6,x6,xx,xx
        style_check
      "
      ;;
    'datesort.c')       ## TEST
      echo "
        gcc_compile
        c_safe_apis
        gen_and_run::1,2,3,10,100,1000,x,x,x,x,x
        style_check
      "
      ;;
    'radixsort.c')      ## TEST
      echo "
        gcc_compile
        c_safe_apis
        gen_and_run:radixsort:s1,s1000,b1000,h1000,h1000,x,x,x,x,x
        gen_and_run:qsstack:1,10,100,100,1000,r1000,R1000,c1000,x,x,x
      "
      ;;
    'prefixes.c')       ## TEST
      echo "
        gcc_compile
        c_safe_apis
        gen_and_run::task,aa10,aa100,aa,aba1,aba7,aba,1,2,3,4,5,7,x,x,x,x,x,x,x
        style_check
      "
      ;;
    'kmpall.c')         ## TEST
      echo "
        gcc_compile
        c_safe_apis
        gen_and_run:kmpbmall:k.lect,b.lect,aa10/10,aa10/100,aa100/10,aa,aa
        gen_and_run:kmpbmall:ab10/10,ab10/100,ab100/10,ab,ab,ab
        gen_and_run:kmpbmall:aba4/10,aba7/7,aba10/4,aba,aba,aba
        gen_and_run:kmpbmall:k.y5/1000,k.y10/1000,k.y10/10,k.n10/1000,k.n5/1000
        gen_and_run:kmpbmall:b.y5/1000,b.y10/1000,b.y10/10,b.n10/1000,b.n5/1000
        gen_and_run:kmpbmall:k.y,k.n,k.y,k.n,b.y,b.n,b.y,b.n,x,x,x,x,x,x
        gen_and_run:kmpbmall:aab30/60,aab30000/60000
        gen_and_run:kmpbmall:aac30/60,aac30000/60000
      "
      ;;
    'pword.c')          ## TEST
      echo "
        gcc_compile
        c_safe_apis
        gen_and_run::task,aa10/10,aa10/100,aa100/10,aa,aa
        gen_and_run::ab10/10,ab10/100,ab100/10,ab,ab,ab
        gen_and_run::aba4/10,aba7/7,aba10/4,aba,aba,aba
        gen_and_run::y10/100,y100/100,y100/10,n10/100,n100/100,n100/10
        gen_and_run::y1000/1000,n1000/1000,y,n,y,n,x,x,x,x
        gen_and_run::aab30/60,aab30000/60000
        gen_and_run::aac30/60,aac30000/60000
      "
      ;;
    'bmall.c')          ## TEST
      echo "
        gcc_compile
        c_safe_apis
        gen_and_run:kmpbmall:k.lect,b.lect,aa10/10,aa10/100,aa100/10,aa,aa
        gen_and_run:kmpbmall:ab10/10,ab10/100,ab100/10,ab,ab,ab
        gen_and_run:kmpbmall:aba4/10,aba7/7,aba10/4,aba,aba,aba
        gen_and_run:kmpbmall:k.y5/1000,k.y10/1000,k.y10/10,k.n10/1000,k.n5/1000
        gen_and_run:kmpbmall:b.y5/1000,b.y10/1000,b.y10/10,b.n10/1000,b.n5/1000
        gen_and_run:kmpbmall:k.y,k.n,k.y,k.n,b.y,b.n,b.y,b.n,x,x,x,x,x,x
        gen_and_run:kmpbmall:aab30/60,aab30000/60000
        gen_and_run:kmpbmall:aac30/60,aac30000/60000
        style_check
      "
      ;;
    'extstop.c')        ## TEST
      echo "
        gcc_compile
        c_safe_apis
        gen_and_run::k.lect,b.lect,aa10/10,aa10/100,aa100/10,aa,aa
        gen_and_run::ab10/10,ab10/100,ab100/10,ab,ab,ab
        gen_and_run::aba4/10,aba7/7,aba10/4,aba,aba,aba
        gen_and_run::k.y5/1000,k.y10/1000,k.y10/10,k.n10/1000,k.n5/1000
        gen_and_run::b.y5/1000,b.y10/1000,b.y10/10,b.n10/1000,b.n5/1000
        gen_and_run::k.y,k.n,k.y,k.n,b.y,b.n,b.y,b.n,x,x,x,x,x,x
        gen_and_run::aab30/60,aab30000/60000
        gen_and_run::aac30/60,aac30000/60000
        style_check
      "
      ;;
    'rangemax.c')       ## TEST
      echo "
        gcc_compile
        c_safe_apis
        gen_and_run::10/10,100/100,1e5/1e3
        gen_and_run::max/5e2,1e3/max,1e4/max,1e5/max,max/max,x,x,x,x
        style_check
      "
      ;;
    'rangehd.c')        ## TEST
      echo "
        gcc_compile
        c_safe_apis
        gen_and_run::10/10,100/100,1e5/1e3
        gen_and_run::max/5e2,1e3/max,1e4/max,1e5/max,max/max,x,x,x,x
        style_check
      "
      ;;
    'randehd.c')        ## TEST
      missnamed_tests_for 'rangehd.c'
      ;;
    'rangeh.c')         ## TEST
      missnamed_tests_for 'rangehd.c'
      ;;
    'rengehd.c')        ## TEST
      missnamed_tests_for 'rangehd.c'
      ;;
    'rangehd(1).c')     ## TEST
      missnamed_tests_for 'rangehd.c'
      ;;
    'rangepeak.c')      ## TEST
      echo "
        gcc_compile
        c_safe_apis
        gen_and_run::s10/10,s100/100,10/10,100/100,1e5/1e3
        gen_and_run::max/5e2,1e3/max,1e4/max,1e5/max,max/max,x,x,x,x
        style_check
      "
      ;;
    'rangegcd.c')       ## TEST
      echo "
        gcc_compile
        c_safe_apis
        gen_and_run::p10/10,p10/100,p10/1e3,p10/1e4,p10/5e5,p,p,p
        gen_and_run::p10/10,p100/100,p1e3/1e3,p1e4/1e4,pmax/5e5,p,p,p
        gen_and_run::f10/10,f10/100,f10/1e3,f10/1e4,f10/5e5,f,f,f
        gen_and_run::f10/10,f100/100,f1e3/1e3,f1e4/1e4,fmax/5e5,f,f,f
        gen_and_run::r10/10,r10/100,r10/1e3,r10/1e4,r10/5e5,r,r,r
        gen_and_run::r10/10,r100/100,r1e3/1e3,r1e4/1e4,rmax/5e5,r,r,r
        gen_and_run::s10/10,s10/100,s10/1e3,s10/1e4,s10/5e5,s,s,s
        gen_and_run::s10/10,s100/100,s1e3/1e3,s1e4/1e4,smax/5e5,s,s,s
        gen_and_run::10/10,100/100,1e3/1e3,1e4/1e4,max/5e5,x,x,x
        style_check
      "
      ;;
    'maxprod.c')        ## TEST
      echo "
        gcc_compile
        c_safe_apis
        gen_and_run::test1
        gen_and_run::s10,s10,s10,s100,s1000,10,100,1000,max,x,x,x,x
      "
      ;;
    '2024-ads/m2-exam.c') ## TEST
      tests_for "2024-ads/m2-exam-$VARIANT.c"
      ;;
    '2024-ads/m2-exam-z1.c') ## TEST
      echo "
        gcc_compile
        c_safe_apis
        gen_and_run:kmpbmall:k.lect,b.lect,aa10/10,aa10/100,aa100/10,aa,aa
        gen_and_run:kmpbmall:ab10/10,ab10/100,ab100/10,ab,ab,ab
        gen_and_run:kmpbmall:aba4/10,aba7/7,aba10/4,aba,aba,aba
        gen_and_run:kmpbmall:k.y5/1000,k.y10/1000,k.y10/10,k.n10/1000,k.n5/1000
        gen_and_run:kmpbmall:b.y5/1000,b.y10/1000,b.y10/10,b.n10/1000,b.n5/1000
        gen_and_run:kmpbmall:k.y,k.n,k.y,k.n,b.y,b.n,b.y,b.n,x,x,x,x,x,x
        gen_and_run:kmpbmall:aab30/60,aab30000/60000
        gen_and_run:kmpbmall:aac30/60,aac30000/60000
      "
      ;;
    '2024-ads/m2-exam-z2.c') ## TEST
      echo "
        gcc_compile
        c_safe_apis
        gen_and_run:kmpbmall:k.lect,b.lect,aa10/10,aa10/100,aa100/10,aa,aa
        gen_and_run:kmpbmall:ab10/10,ab10/100,ab100/10,ab,ab,ab
        gen_and_run:kmpbmall:aba4/10,aba7/7,aba10/4,aba,aba,aba
        gen_and_run:kmpbmall:k.y5/1000,k.y10/1000,k.y10/10,k.n10/1000,k.n5/1000
        gen_and_run:kmpbmall:b.y5/1000,b.y10/1000,b.y10/10,b.n10/1000,b.n5/1000
        gen_and_run:kmpbmall:k.y,k.n,k.y,k.n,b.y,b.n,b.y,b.n,x,x,x,x,x,x
        gen_and_run:kmpbmall:aab30/60,aab30000/60000
        gen_and_run:kmpbmall:aac30/60,aac30000/60000
      "
      ;;
    '2024-ads/m2-exam-z3.c') ## TEST
      echo "
        gcc_compile
        c_safe_apis
        gen_and_run:$TASKS/quicksort/gen_and_run.py:1,10,100/1,100/17,1000,x,x,x
        gen_and_run:$TASKS/quicksort/gen_and_run.py:1,10,r1000,R1000,c1000,x,x,x
        style_check
        redudand_brackets
      "
      ;;
    '2024-ads/m2-exam-z4.c') ## TEST
      echo "
        gcc_compile
        c_safe_apis
        gen_and_run:rangenwords:10/10,100/100,1e5/1e3
        gen_and_run:rangenwords:max/5e2,1e3/max,1e4/max,1e5/max,max/max,x,x,x,x
        style_check
        redudand_brackets
      "
      ;;
    '2024-ads/m2-exam-z5.c') ## TEST
      echo "
        gcc_compile
        c_safe_apis
        gen_and_run:shingles:task,task/2,task/3,task/4,task/5,task/6
        gen_and_run:shingles:w100/100/10,w1e3/1e3/10,w1e3/1e3/100,w1e4/1e4/100
        gen_and_run:shingles:w200/300/40,w1e4/1e4/1e3,w,w,w,w,w
        gen_and_run:shingles:w100/100/10+,w1e3/1e3/10+,w1e3/1e3/100+,w1e4/1e4/50+
        gen_and_run:shingles:w200/300/40+,w3e4/3e4/50+,w1e4/1e4/50+,w+,w+,w+,w+
        gen_and_run:shingles:b100/100/10,b3e4/3e4/1e3,b1e3/1e3/10,b1e4/1e4/100
        gen_and_run:shingles:b200/300/40,b2e4/8e4/1e3,b1e3/1e3/100,b,b,b,b,b
        gen_and_run:shingles:a100/100/10,a1e3/1e3/10,a1e3/1e3/100,a1e4/1e4/100
        gen_and_run:shingles:a200/300/40,a3e4/3e4/1e3,a3e4/a3e4/1e4,a,a,a,a,a
        gen_and_run:shingles:a3e4/a3e4/1e4
        gen_and_run:shingles:100/100/10,1e3/1e3/10,1e3/1e3/100,1e4/1e4/100
        gen_and_run:shingles:200/300/40,2e4/4e4/1e3,x,x,x,x,x,x,+,+,+,+,+,+
        style_check
        redudand_brackets
      "
      ;;
    '2024-ads/m2-exam-z6.c') ## TEST
      echo "
        gcc_compile
        c_safe_apis
        gen_and_run:rangehash:10/10,100/100,1e5/1e3
        gen_and_run:rangehash:max/5e2,1e3/max,1e4/max,1e5/max,max/max,x,x,x,x
        style_check
        redudand_brackets
      "
      ;;
    '2024-ads/m2-exam-z7.c') ## TEST
      echo "
        gcc_compile
        c_safe_apis
        gen_and_run:nth:10,20,20,20,20,100,100,1e3,1e4,1e5,1,2,3,4,5
        gen_and_run:nth:10,1,2,3,4,5,6,1,2,3,4,5,6,1,2,3,4,5,6,1,2,3,4,5,6
        gen_and_run:nth:10,x,x,x,x,x,x,x,x,x,x,x,x,x
        style_check
        redudand_brackets
      "
      ;;
    '2024-ads/m2-exam-z8.c') ## TEST
      echo "
        gcc_compile
        c_safe_apis
        gen_and_run:quickstrsort:task,1,2,3,4,5,10,20,50,50
        gen_and_run:quickstrsort:10,20,50,100,1000,max,x,x,x,x,x
        gen_and_run:quickstrsort:10,20,50,100,1000,max,x,x,x,x,x
        gen_and_run:quickstrsort:10,20,50,100,1000,max,x,x,x,x,x
        style_check
        redudand_brackets
      "
      ;;
    '2025/ads/m2-defence.c') ## TEST
      tests_for "2025/ads/m2-defence-$VARIANT.c"
      ;;
    '2025/ads/m2-defence-z1.c') ## TEST
      echo "
        gcc_compile
        c_safe_apis
        gen_and_run:kmpbmall:k.lect,b.lect,aa10/10,aa10/100,aa100/10,aa,aa
        gen_and_run:kmpbmall:ab10/10,ab10/100,ab100/10,ab,ab,ab
        gen_and_run:kmpbmall:aba4/10,aba7/7,aba10/4,aba,aba,aba
        gen_and_run:kmpbmall:k.y5/1000,k.y10/1000,k.y10/10,k.n10/1000,k.n5/1000
        gen_and_run:kmpbmall:b.y5/1000,b.y10/1000,b.y10/10,b.n10/1000,b.n5/1000
        gen_and_run:kmpbmall:k.y,k.n,k.y,k.n,b.y,b.n,b.y,b.n,x,x,x,x,x,x
        gen_and_run:kmpbmall:aab30/60,aab30000/60000
        gen_and_run:kmpbmall:aac30/60,aac30000/60000
      "
      ;;
    '2025/ads/m2-defence-z2.c') ## TEST
      echo "
        gcc_compile
        c_safe_apis
        gen_and_run:kmpbmall:k.lect,b.lect,aa10/10,aa10/100,aa100/10,aa,aa
        stop_after_first_failed_test
        gen_and_run:kmpbmall:k.y5/1000,k.y10/1000,k.y10/10,k.n10/1000,k.n5/1000
        stop_after_first_failed_test
        gen_and_run:kmpbmall:ab10/10,ab10/100,ab100/10,ab,ab,ab
        gen_and_run:kmpbmall:aba4/10,aba7/7,aba10/4,aba,aba,aba
        gen_and_run:kmpbmall:b.y5/1000,b.y10/1000,b.y10/10,b.n10/1000,b.n5/1000
        gen_and_run:kmpbmall:k.y,k.n,k.y,k.n,b.y,b.n,b.y,b.n,x,x,x,x,x,x
        gen_and_run:kmpbmall:aab30/60,aab30000/60000
        gen_and_run:kmpbmall:aac30/60,aac30000/60000
      "
      ;;
    '2025/ads/m2-defence-z3.c') ## TEST
      echo "
        gcc_compile
        c_safe_apis
        gen_and_run:$TASKS/quicksort/gen_and_run.py:1,10,100/1,100/17,1000,x,x,x
        gen_and_run:$TASKS/quicksort/gen_and_run.py:1,10,r1000,R1000,c1000,x,x,x
        style_check
        redudand_brackets
      "
      ;;
    '2025/ads/m2-defence-z4.c') ## TEST
      echo "
        gcc_compile
        c_safe_apis
        gen_and_run:rangenwords:10/10,100/100,1e5/1e3
        gen_and_run:rangenwords:max/5e2,1e3/max,1e4/max,1e5/max,max/max,x,x,x,x
        style_check
        redudand_brackets
      "
      ;;
    '2025/ads/m2-defence-z5.c') ## TEST
      echo "
        gcc_compile
        c_safe_apis
        gen_and_run:shingles:task,task/2,task/3,task/4,task/5,task/6
        stop_after_first_failed_test
        gen_and_run:shingles:w100/100/10,w1e3/1e3/10,w1e3/1e3/100,w1e4/1e4/100
        stop_after_first_failed_test
        gen_and_run:shingles:w200/300/40,w1e4/1e4/1e3,w,w,w,w,w
        gen_and_run:shingles:w100/100/10+,w1e3/1e3/10+,w1e3/1e3/100+,w1e4/1e4/50+
        gen_and_run:shingles:w200/300/40+,w3e4/3e4/50+,w1e4/1e4/50+,w+,w+,w+,w+
        gen_and_run:shingles:b100/100/10,b3e4/3e4/1e3,b1e3/1e3/10,b1e4/1e4/100
        gen_and_run:shingles:b200/300/40,b2e4/8e4/1e3,b1e3/1e3/100,b,b,b,b,b
        gen_and_run:shingles:a100/100/10,a1e3/1e3/10,a1e3/1e3/100,a1e4/1e4/100
        gen_and_run:shingles:a200/300/40,a3e4/3e4/1e3,a3e4/a3e4/1e4,a,a,a,a,a
        gen_and_run:shingles:a3e4/a3e4/1e4
        gen_and_run:shingles:100/100/10,1e3/1e3/10,1e3/1e3/100,1e4/1e4/100
        gen_and_run:shingles:200/300/40,2e4/4e4/1e3,x,x,x,x,x,x,+,+,+,+,+,+
        style_check
        redudand_brackets
      "
      ;;
    '2025/ads/m2-defence-z6.c') ## TEST
      echo "
        gcc_compile
        c_safe_apis
        gen_and_run:rangehash:10/10,100/100,1e5/1e3
        gen_and_run:rangehash:max/5e2,1e3/max,1e4/max,1e5/max,max/max,x,x,x,x
        style_check
        redudand_brackets
      "
      ;;
    '2025/ads/m2-defence-z7.c') ## TEST
      echo "
        gcc_compile
        c_safe_apis
        gen_and_run:nth:10,20,20,20,20,100,100,1e3,1e4,1e5,1,2,3,4,5
        stop_after_first_failed_test
        gen_and_run:nth:10,1,2,3,4,5,6,1,2,3,4,5,6,1,2,3,4,5,6,1,2,3,4,5,6
        gen_and_run:nth:10,x,x,x,x,x,x,x,x,x,x,x,x,x
        style_check
        redudand_brackets
      "
      ;;
    '2025/ads/m2-defence-z8.c') ## TEST
      echo "
        gcc_compile
        c_safe_apis
        gen_and_run:quickstrsort:task,1,2,3,4,5,10,20,50,50
        gen_and_run:quickstrsort:10,20,50,100,1000,max,x,x,x,x,x
        gen_and_run:quickstrsort:10,20,50,100,1000,max,x,x,x,x,x
        gen_and_run:quickstrsort:10,20,50,100,1000,max,x,x,x,x,x
        style_check
        redudand_brackets
      "
      ;;
  esac
}

tests_for_ads_3mod() {
  # Комментарии "## TEST" обязательны, по ним грепаются имена тестов
  case "$1" in
    'qsstack.c')        ## TEST
      echo "
        gcc_compile
        c_safe_apis
        gen_and_run:radixsort:s1,s1000,b1000,h1000,h1000,x,x,x,x,x
        gen_and_run:qsstack:1,10,100,100,1000,r1000,R1000,c1000,x,x,x
        redudand_brackets
        style_check
      "
      ;;
    'qssort.c')         ## TEST
      missnamed_tests_for 'qsstack.c'
      ;;
    'qsstack(1).c')     ## TEST
      missnamed_tests_for 'qsstack.c'
      ;;
    'qsstrack.c')       ## TEST
      missnamed_tests_for 'qsstack.c'
      ;;
    'stackmachine.c')   ## TEST
      echo "
        gcc_compile
        c_safe_apis
        gen_and_run::i5,i5,i5,i5,i5,i5,i5,i5,i5,i5,i5,i5
        gen_and_run::i5,i5,i5,i5,i6,i6,i6,i6,i7,i7,i7,i7
        gen_and_run::10,i10,20,ai20,ai20,ai20,ai20
        gen_and_run::a1e2,i1e2,i1e3,1e4,max,dmax,x,x,x
        gen_and_run_opt::a1e2,i1e2,i1e3,1e4,max,dmax,x,x,x
        redudand_brackets
        style_check
      "
      ;;
    'circbuf.c')        ## TEST
      echo "
        gcc_compile
        c_safe_apis
        gen_and_run::r1,r2,r3,r5,r8,r13,r21,r34,r100,r1e3,r1e4,rmax,r,r
        gen_and_run::d1,d2,d3,d5,d8,d13,d21,d34,d100,d1e3,d1e4,dmax,d,d
        gen_and_run::1,2,3,5,8,13,21,34,100,1e3,1e4,max,r,r,d,d,x,x,x,x
        redudand_brackets
        style_check
      "
      ;;
    'cirbuf.c')         ## TEST
      missnamed_tests_for 'circbuf.c'
      ;;
    'circduf.c')        ## TEST
      missnamed_tests_for 'circbuf.c'
      ;;
    'qmax.c')           ## TEST
      echo "
        gcc_compile
        c_safe_apis
        gen_and_run::a10,a10,a1e2,d1e2,a1e3,d1e3,a1e4,d1e4,amax,dmax,a,d
        gen_and_run::r10,f10,r1e2,f1e2,r1e3,f1e3,r1e4,f1e4,rmax,fmax,r,f
        gen_and_run::q10,q1e2,q1e3,q1e4,qmax,q,q
        gen_and_run::a,d,r,f,q,x,x,x,x,max,max,max,max
        gen_and_run_opt::a,d,r,f,q,x,x,x,x,max,max,max,max
        style_check
        redudand_brackets
      "
      ;;
    'qmax.c.c')         ## TEST
      missnamed_tests_for 'qmax.c'
      ;;
    'qmax(1).c')        ## TEST
      missnamed_tests_for 'qmax.c'
      ;;
    'qmax(2).c')        ## TEST
      missnamed_tests_for 'qmax.c'
      ;;
    'merge.c')          ## TEST
      echo "
        gcc_compile
        c_safe_apis
        gen_and_run::task,10/100,10/1e3,1e2/1e3,1e2/1e4,1e2/1e5
        gen_and_run::1e2/max,1e3/max,max/max,x,x,x,x
        style_check
        redudand_brackets
      "
      ;;
    'ptest.c')          ## TEST
      missnamed_tests_for 'merge.c'
      ;;
    'merge.c.c')        ## TEST
      missnamed_tests_for 'merge.c'
      ;;
    'cluster.c')        ## TEST
      echo "
        gcc_compile
        c_safe_apis
        gen_and_run::1.1/1.10,1.10/2.100,5.10/3.100,5.100/3.100
        gen_and_run::10.10/10.10,10.100/10.10,10.100/10.100
        gen_and_run::10.1e3/1e2.1e4,10.1e4/1e3.1e4,10.1e3/1e4.1e5
        gen_and_run::10.max/1e3.max,10.max/max.max,x,x,x,x
        redudand_brackets
        style_check
      "
      ;;
    'cluster.c.c')      ## TEST
      missnamed_tests_for 'cluster.c'
      ;;
    'cluster (1).c')    ## TEST
      missnamed_tests_for 'cluster.c'
      ;;
    'listisort.c')      ## TEST
      echo "
        gcc_compile
        c_safe_apis
        gen_and_run:radixsort:s1,s1000,b1000,h1000,h1000,7000
        gen_and_run:qsstack:1,10,100,100,1000,r1000,R1000,c1000,7000
        redudand_brackets
        style_check
      "
      ;;
    'listbsort.c')      ## TEST
      echo "
        gcc_compile:c
        c_safe_apis
        call_external_function:listbsort
        gen_and_run::1,5,5,5,10,20,50,max,max,max,x,x,x,x,x,x,x,x
        redudand_brackets
        style_check
      "
      ;;
    'listbsort(1).c')   ## TEST
      missnamed_tests_for 'listbsort.c'
      ;;
    'ranklist.c')       ## TEST
      echo "
        gcc_compile
        c_safe_apis
        gen_and_run::a10,a10,a10,a10,a10,r1e2,r1e3,r1e4,rmax,rmax
        gen_and_run::d10,d1e2,d1e3,d1e4,dmax,dmax,max,x,x,x,x
        style_check
        redudand_brackets
      "
      ;;
    'ranklist.c(1).txt')## TEST
      echo "
        unknown_file:return
      "
      ;;
    'ranktree.c')       ## TEST
      echo "
        gcc_compile
        c_safe_apis
        gen_and_run::a10,a10,a10,a10,a10,r1e2,r1e3,r1e4,rmax,rmax
        gen_and_run::d10,d1e2,d1e3,d1e4,dmax,dmax,max,x,x,x,x
        style_check
        redudand_brackets
      "
      ;;
    'ranftree.c')       ## TEST
      missnamed_tests_for 'ranktree.c'
      ;;
    'lexavl.c')         ## TEST
      echo "
        gcc_compile
        c_safe_apis
        gen_and_run::task
        gen_and_run::a10,a20,a50,a100,a200,a500,a1e3,a2e3,a5e3,a1e4,a5e4,amax,a,a,a,a
        gen_and_run::r10,r20,r50,r100,r200,r500,r1e3,r2e3,r5e3,r1e4,r5e4,rmax,r,r,r,r
        gen_and_run::f10,f20,f50,f100,f200,f500,f1e3,f2e3,f5e3,f1e4,f5e4,fmax,f,f,f,f
        gen_and_run::10,20,50,100,200,500,1e3,2e3,5e3,1e4,5e4,max,x,x,x,x
        style_check
        redudand_brackets
      "
      ;;
    'disparray.c')      ## TEST
      echo "
        gcc_compile
        c_safe_apis
        gen_and_run::10/7,20/7,50/7,100/19,200/97,1e3/293,5e3/997
        gen_and_run::10/7,1e4/1999,2e4/4999,5e4/9973,max/max,x,x,x
        style_check
        redudand_brackets
      "
      ;;
    'displayarray.c')   ## TEST
      missnamed_tests_for 'disparray.c'
      ;;
    'displarray.c')     ## TEST
      missnamed_tests_for 'disparray.c'
      ;;
    'disparayy.c')      ## TEST
      missnamed_tests_for 'disparray.c'
      ;;
    'zeroxor.c')        ## TEST
      echo "
        gcc_compile
        c_safe_apis
        gen_and_run::task,r10,r20,r50,r100,r1e3,r1e4,rmax,r,r,r,r
        gen_and_run::c10,c20,c50,c100,c1e3,c1e4,cmax,c,c,c,c
        gen_and_run::i10,i20,i50,i100,i1e3,i1e4,imax,i,i,i,i
        style_check
        redudand_brackets
      "
      ;;
    'ptrie.c')          ## TEST
      echo "
        gcc_compile
        c_safe_apis
        gen_and_run::sr10,sr100,sr1e3,srmax,sd10,sd100,sd1e3,sdmax,s,s,s
        gen_and_run::br10,br100,br1e3,brmax,bd10,bd100,bd1e3,bdmax,b,b,b
        gen_and_run::hr10,hr100,hr1e3,hrmax,hd10,hd100,hd1e3,hdmax,h,h,h
        gen_and_run::r10,r100,r1e3,rmax,d10,d100,d1e3,dmax,x,x,x
        style_check
        redudand_brackets
      "
      ;;
    'ptrie.c(1).txt')   ## TEST
      echo "
        unknown_file:return
      "
      ;;
    'sadghk.c')         ## TEST
      echo "
        missnamed:в_следующий_раз_письмо_с_таким_вложением_просто_удалю
      "
      ;;
    '2024-ads/m3-exam.c') ## TEST
      tests_for "2024-ads/m3-exam-$VARIANT.c"
      ;;
    '2024-ads/m3-exam-z1.c') ## TEST
      echo "
        gcc_compile
        c_safe_apis
        gen_and_run:$TASKS/mergesort/gen_and_run.py:o1,o2,o3,o4,o5,o6,o7,o8,o9,o10,o11,o12
        gen_and_run:$TASKS/mergesort/gen_and_run.py:f1,f2,f3,f4,f5,f6,f7,f8,f9,f10,f11,f12
        gen_and_run:$TASKS/mergesort/gen_and_run.py:s1,s2,s3,s4,s5,s6,s7,s8,s9,s10,s11,s12
        gen_and_run:$TASKS/mergesort/gen_and_run.py:s1,s10,s100,s200,b200,b1000,b1000
        gen_and_run:$TASKS/mergesort/gen_and_run.py:b10000,b10000,b10000
      "
      ;;
    '2024-ads/m3-exam-z2.c') ## TEST
      echo "
        gcc_compile
        c_safe_apis
        gen_and_run:$TASKS/mergesort/gen_and_run.py:o1,o2,o3,o4,o5,o6,o7,o8,o9,o10,o11,o12
        gen_and_run:$TASKS/mergesort/gen_and_run.py:f1,f2,f3,f4,f5,f6,f7,f8,f9,f10,f11,f12
        gen_and_run:$TASKS/mergesort/gen_and_run.py:s1,s2,s3,s4,s5,s6,s7,s8,s9,s10,s11,s12
        gen_and_run:$TASKS/mergesort/gen_and_run.py:s1,s10,s100,s200,b200,b1000,b1000
        gen_and_run:$TASKS/mergesort/gen_and_run.py:b10000,b10000,b10000
      "
      ;;
    '2024-ads/m3-exam-z3.c') ## TEST
      echo "
        gcc_compile
        c_safe_apis
        gen_and_run:$TASKS/mergesort/gen_and_run.py:o1,o2,o3,o4,o5,o6,o7,o8,o9,o10,o11,o12
        gen_and_run:$TASKS/mergesort/gen_and_run.py:f1,f2,f3,f4,f5,f6,f7,f8,f9,f10,f11,f12
        gen_and_run:$TASKS/mergesort/gen_and_run.py:s1,s2,s3,s4,s5,s6,s7,s8,s9,s10,s11,s12
        gen_and_run:$TASKS/mergesort/gen_and_run.py:s1,s10,s100,s200,b200,b1000,b1000
        gen_and_run:$TASKS/mergesort/gen_and_run.py:b10000,b10000,b10000
        style_check
        redudand_brackets
      "
      ;;
    '2024-ads/m3-exam-z4.c') ## TEST
      echo "
        gcc_compile
        c_safe_apis
        gen_and_run:$TASKS/mergesort/gen_and_run.py:o1,o2,o3,o4,o5,o6,o7,o8,o9,o10,o11,o12
        gen_and_run:$TASKS/mergesort/gen_and_run.py:f1,f2,f3,f4,f5,f6,f7,f8,f9,f10,f11,f12
        gen_and_run:$TASKS/mergesort/gen_and_run.py:s1,s2,s3,s4,s5,s6,s7,s8,s9,s10,s11,s12
        gen_and_run:$TASKS/mergesort/gen_and_run.py:s1,s10,s100,s200,b200,b1000,b1000
        gen_and_run:$TASKS/mergesort/gen_and_run.py:b10000,b10000,b10000
        style_check
        redudand_brackets
      "
      ;;
    '2024-ads/m3-exam-z5.c') ## TEST
      echo "
        gcc_compile
        c_safe_apis
        gen_and_run:freq-dict:task,100/10,100/10,100/10,100/100,1e3/1e2,1e4/1e2
        gen_and_run:freq-dict:1e4/1e2,1e5/1e2,1e6/1e3,1e6/1e4,x,x,x,x,x,x,x,x
        gen_and_run:freq-dict:1e4/1e2m,1e5/1e2m,1e6/1e3m,1e6/1e4m,m,m,m,m,m,m,m,m
        style_check
        redudand_brackets
      "
      ;;
    '2024-ads/m3-exam-z6.c') ## TEST
      echo "
        gcc_compile
        c_safe_apis
        gen_and_run:pair-brackets:task,small/10,small/20,small/100,small/1000
        gen_and_run:pair-brackets:mid/10,mid/20,mid/100,mid/1000,small,mid
        gen_and_run:pair-brackets:big/10,big/20,big/100,big/1000,big,big,big
        gen_and_run:pair-brackets:small,mid,big,x,x,x,x,x,x
        style_check
        redudand_brackets
      "
      ;;
    '2024-ads/m3-exam-z7.c') ## TEST
      echo "
        gcc_compile
        c_safe_apis
        gen_and_run:$TASKS/circbuf/gen_and_run.py:r1,r2,r3,r5,r8,r13,r21,r34
        gen_and_run:$TASKS/circbuf/gen_and_run.py:r1,r100,r1e3,r1e4,rmax,r,r
        gen_and_run:$TASKS/circbuf/gen_and_run.py:d1,d2,d3,d5,d8,d13,d21,d34
        gen_and_run:$TASKS/circbuf/gen_and_run.py:d1,d100,d1e3,d1e4,dmax,d,d
        gen_and_run:$TASKS/circbuf/gen_and_run.py:1,2,3,5,8,13,21,34
        gen_and_run:$TASKS/circbuf/gen_and_run.py:1,100,1e3,1e4,max,r,r,d,d,x,x,x,x
        style_check
        redudand_brackets
      "
      ;;
    '2024-ads/m3-exam-z8.c') ## TEST
      echo "
        gcc_compile
        c_safe_apis
        gen_and_run:deque:r1,r2,r3,r5,r8,r13,r21,r34,r100,r1e3,r1e4,rmax,r,r
        gen_and_run:deque:d1,d2,d3,d5,d8,d13,d21,d34,d100,d1e3,d1e4,dmax,d,d
        gen_and_run:deque:1,2,3,5,8,13,21,34,100,1e3,1e4,max,r,r,d,d,x,x,x,x
        style_check
        redudand_brackets
      "
      ;;
    '2025/ads/m3-defence.c') ## TEST
      tests_for "2025/ads/m3-defence-$VARIANT.c"
      ;;
    '2025/ads/m3-defence-z1.c') ## TEST
      echo "
        gcc_compile
        c_safe_apis
        gen_and_run:$TASKS/mergesort/gen_and_run.py:o1,o2,o3,o4,o5,o6,o7,o8,o9,o10,o11,o12
        gen_and_run:$TASKS/mergesort/gen_and_run.py:f1,f2,f3,f4,f5,f6,f7,f8,f9,f10,f11,f12
        gen_and_run:$TASKS/mergesort/gen_and_run.py:s1,s2,s3,s4,s5,s6,s7,s8,s9,s10,s11,s12
        gen_and_run:$TASKS/mergesort/gen_and_run.py:s1,s10,s100,s200,b200,b1000,b1000
        gen_and_run:$TASKS/mergesort/gen_and_run.py:b10000,b10000,b10000
      "
      ;;
    '2025/ads/m3-defence-z2.c') ## TEST
      echo "
        gcc_compile
        c_safe_apis
        gen_and_run:$TASKS/mergesort/gen_and_run.py:o10,f10,s10,b10
	stop_after_first_failed_test
        gen_and_run:$TASKS/mergesort/gen_and_run.py:o1,o2,o3,o4,o5,o6,o7,o8,o9,o10,o11,o12
        gen_and_run:$TASKS/mergesort/gen_and_run.py:f1,f2,f3,f4,f5,f6,f7,f8,f9,f10,f11,f12
        gen_and_run:$TASKS/mergesort/gen_and_run.py:s1,s2,s3,s4,s5,s6,s7,s8,s9,s10,s11,s12
        gen_and_run:$TASKS/mergesort/gen_and_run.py:s1,s10,s100,s200,b200,b1000,b1000
        gen_and_run:$TASKS/mergesort/gen_and_run.py:b10000,b10000,b10000
      "
      ;;
    '2025/ads/m3-defence-z3.c') ## TEST
      echo "
        gcc_compile
        c_safe_apis
        gen_and_run:$TASKS/mergesort/gen_and_run.py:o10,f10,s10,b10
	stop_after_first_failed_test
        gen_and_run:$TASKS/mergesort/gen_and_run.py:o1,o2,o3,o4,o5,o6,o7,o8,o9,o10,o11,o12
        gen_and_run:$TASKS/mergesort/gen_and_run.py:f1,f2,f3,f4,f5,f6,f7,f8,f9,f10,f11,f12
        gen_and_run:$TASKS/mergesort/gen_and_run.py:s1,s2,s3,s4,s5,s6,s7,s8,s9,s10,s11,s12
        gen_and_run:$TASKS/mergesort/gen_and_run.py:s1,s10,s100,s200,b200,b1000,b1000
        gen_and_run:$TASKS/mergesort/gen_and_run.py:b10000,b10000,b10000
        style_check
        redudand_brackets
      "
      ;;
    '2025/ads/m3-defence-z4.c') ## TEST
      echo "
        gcc_compile
        c_safe_apis
        gen_and_run:$TASKS/mergesort/gen_and_run.py:o1,o2,o3,o4,o5,o6,o7,o8,o9,o10,o11,o12
        gen_and_run:$TASKS/mergesort/gen_and_run.py:f1,f2,f3,f4,f5,f6,f7,f8,f9,f10,f11,f12
        gen_and_run:$TASKS/mergesort/gen_and_run.py:s1,s2,s3,s4,s5,s6,s7,s8,s9,s10,s11,s12
        gen_and_run:$TASKS/mergesort/gen_and_run.py:s1,s10,s100,s200,b200,b1000,b1000
        gen_and_run:$TASKS/mergesort/gen_and_run.py:b10000,b10000,b10000
        style_check
        redudand_brackets
      "
      ;;
    '2025/ads/m3-defence-z5.c') ## TEST
      echo "
        gcc_compile
        c_safe_apis
        gen_and_run:freq-dict:task,100/10,100/10,100/10,100/100,1e3/1e2,1e4/1e2
	stop_after_first_failed_test
        gen_and_run:freq-dict:1e4/1e2,1e5/1e2,1e6/1e3,1e6/1e4,x,x,x,x,x,x,x,x
        gen_and_run:freq-dict:1e4/1e2m,1e5/1e2m,1e6/1e3m,1e6/1e4m,m,m,m,m,m,m,m,m
        style_check
        redudand_brackets
      "
      ;;
    '2025/ads/m3-defence-z6.c') ## TEST
      echo "
        gcc_compile
        c_safe_apis
        gen_and_run:pair-brackets:task,small/10,small/20,small/100,small/1000
        gen_and_run:pair-brackets:mid/10,mid/20,mid/100,mid/1000,small,mid
        gen_and_run:pair-brackets:big/10,big/20,big/100,big/1000,big,big,big
        gen_and_run:pair-brackets:small,mid,big,x,x,x,x,x,x
        style_check
        redudand_brackets
      "
      ;;
    '2025/ads/m3-defence-z7.c') ## TEST
      echo "
        gcc_compile
        c_safe_apis
        gen_and_run:$TASKS/circbuf/gen_and_run.py:r1,r2,r3,r5,r8,r13,r21,r34
        stop_after_first_failed_test
        gen_and_run:$TASKS/circbuf/gen_and_run.py:r1,r100,r1e3,r1e4,rmax,r,r
        gen_and_run:$TASKS/circbuf/gen_and_run.py:d1,d2,d3,d5,d8,d13,d21,d34
        gen_and_run:$TASKS/circbuf/gen_and_run.py:d1,d100,d1e3,d1e4,dmax,d,d
        gen_and_run:$TASKS/circbuf/gen_and_run.py:1,2,3,5,8,13,21,34
        gen_and_run:$TASKS/circbuf/gen_and_run.py:1,100,1e3,1e4,max,r,r,d,d,x,x,x,x
        style_check
        redudand_brackets
      "
      ;;
    '2025/ads/m3-defence-z8.c') ## TEST
      echo "
        gcc_compile
        c_safe_apis
        gen_and_run:deque:r1,r2,r3,r5,r8,r13,r21,r34,r100,r1e3,r1e4,rmax,r,r
        gen_and_run:deque:d1,d2,d3,d5,d8,d13,d21,d34,d100,d1e3,d1e4,dmax,d,d
        gen_and_run:deque:1,2,3,5,8,13,21,34,100,1e3,1e4,max,r,r,d,d,x,x,x,x
        style_check
        redudand_brackets
      "
      ;;
  esac
}

tests_for_ib() {
  # Комментарии "## TEST" обязательны, по ним грепаются имена тестов
  case "$1" in
    'ib-lab1-report.md')        ## TEST
      echo "
        style_check
        markdown_gen
      "
      ;;
    'ib-lab1-report@2023.md')   ## TEST
      echo "
        style_check
        markdown_gen
      "
      ;;
    '2024-ib/lab1.md')   ## TEST
      echo "
        style_check
        markdown_gen
      "
      ;;
    'hw1-day-of-week.scm')      ## TEST
      echo "
        style_check
        scheme_check_gracket:x
        scheme_run:hw1_day-of-week:day-of-week
      "
      ;;
    'hw1-square-root.scm')      ## TEST
      echo "
        style_check
        scheme_check_gracket:x
        scheme_run:hw1_square-root:square-equation
      "
      ;;
    '2024-ib/linear-eq.scm')      ## TEST
      echo "
        style_check
        scheme_check_gracket:x
        scheme_run:hw1_linear-eq:linear-equation
      "
      ;;
    'hw1-gcd-lcm.scm')  ## TEST
      echo "
        style_check
        scheme_check_gracket:x
        scheme_run:hw1_gcd-lcm:my-gcd
      "
      ;;
    'ib-lab2-report.md')        ## TEST
      echo "
        style_check
        markdown_gen
      "
      ;;
    'ib-lab2-report@2023.md')   ## TEST
      echo "
        style_check
        markdown_gen
      "
      ;;
    '2024-ib/lab2.md')   ## TEST
      echo "
        style_check
        markdown_gen
      "
      ;;
    'hw1-gcd-lcm.scm')  ## TEST
      echo "
        style_check
        scheme_check_gracket:x
        scheme_run:hw1_gcd-lcm:gcd
      "
      ;;
    'hw2-lists.scm')        ## TEST
      echo "
        style_check
        scheme_check_gracket:x
        scheme_check_complexity
        scheme_run:hw2_lists:my-flatten
        scheme_run:hw2_lists_flatten1:my-flatten1:opt
      "
      ;;
    '2024-ib/lists.scm')        ## TEST
      echo "
        style_check
        scheme_check_gracket:x
        scheme_check_complexity
        scheme_run:hw2_lists2:my-flatten
      "
      ;;
    'hw2-sets.scm')         ## TEST
      echo "
        style_check
        scheme_check_gracket:x
        scheme_check_complexity
        scheme_run:hw2_sets:symmetric-difference
      "
      ;;
    'hw2-strings.scm')      ## TEST
      echo "
        style_check
        scheme_check_gracket:x
        scheme_check_complexity
        scheme_run:hw2_strings:string-trim-left
      "
      ;;
    'hw2-multivectors.scm') ## TEST
      echo "
        style_check
        scheme_check_gracket:x
        scheme_run:hw2_multivectors:make-multi-vector
      "
      ;;
    'hw2-composition.scm')  ## TEST
      echo "
        style_check
        scheme_check_gracket:x
        scheme_run:hw2_composition:o
      "
      ;;
    '2024-ib/merge-sort.scm')  ## TEST
      echo "
        style_check
        scheme_check_gracket:x
        scheme_run:hw2_merge-sort:merge-sort
      "
      ;;
    'hw2-ltr-achieve.scm')  ## TEST
      echo "
        style_check
        scheme_check_gracket:x
        scheme_check_complexity
        scheme_run:hw2_ltr-achieve:list-trim-right
      "
      ;;
    'ib-rk1-report.md')        ## TEST
      echo "
        style_check
        markdown_gen
      "
      ;;
    'ib-lab3-report.md')        ## TEST
      echo "
        style_check
        markdown_gen
      "
      ;;
    'ib-lab3-report@2023.md')   ## TEST
      echo "
        style_check
        markdown_gen
      "
      ;;
    '2024-ib/lab3.md')   ## TEST
      echo "
        style_check
        markdown_gen
      "
      ;;
    'homework3.scm')    ## TEST
      echo "
        style_check
        scheme_check_gracket:x
        scheme_run:hw3_derivative:derivative
        scheme_run:hw3_simplify_achievement:simplify:opt
        scheme_run:hw3_flatten_macro_achievement:flatten:opt
        scheme_run:hw3_mderivative_achievement:mderivative:opt
        style_check
      "
      ;;
    '2024-ib/derivative.scm')    ## TEST
      echo "
        style_check
        scheme_check_gracket:x
        scheme_run:hw3_derivative2:derivative
        scheme_run:hw3_simplify_achievement2:simplify:opt
        scheme_run:hw3_flatten_macro_achievement2:flatten:opt
        style_check
      "
      ;;
    'homework3.rkt')    ## TEST
      missnamed_tests_for 'homework3.scm'
      ;;
    'unit-teest.scm')   ## TEST
      echo "
        missnamed:unit-test.scm
      "
      ;;
    'Dz-3.scm')         ## TEST
      missnamed_tests_for 'homework3.scm'
      ;;
    'homework_3.scm')   ## TEST
      missnamed_tests_for 'homework3.scm'
      ;;
    'hmw ИУ9-11Б Кадыров..rkt')   ## TEST
      missnamed_tests_for 'homework3.scm'
      ;;
    'ДЗ-3.scm')         ## TEST
      missnamed_tests_for 'homework3.scm'
      ;;
    'derivative.rkt')   ## TEST
      missnamed_tests_for 'homework3.scm'
      ;;
    'homework[3].scm')  ## TEST
      missnamed_tests_for 'homework3.scm'
      ;;
    'дз3.rkt')          ## TEST
      missnamed_tests_for 'homework3.scm'
      ;;
    'dz_3.rkt')         ## TEST
      missnamed_tests_for 'homework3.scm'
      ;;
    'homework3.scm.rkt')## TEST
      missnamed_tests_for 'homework3.scm'
      ;;
    'ib-lab4-report.md')        ## TEST
      echo "
        style_check
        markdown_gen
      "
      ;;
    'ib-lab4-report@2023.md')   ## TEST
      echo "
        style_check
        markdown_gen
      "
      ;;
    '2024-ib/lab4.md')   ## TEST
      echo "
        style_check
        markdown_gen
      "
      ;;
    'hw4-memo-lazy.scm')        ## TEST
      echo "
        style_check
        scheme_check_gracket:x
        scheme_run:hw4_1_memo:memoized-factorial
        scheme_run:hw4_2_lazy-lists:lazy-cons
      "
      ;;
    'hw4-read-words.scm')       ## TEST
      echo "
        style_check
        scheme_check_gracket:x
        scheme_gen_and_run:hw4_3_read-words:read-words:task,sp,t,s,n,g,x,x,x,x,x
      "
      ;;
    'hw4-struct.scm')           ## TEST
      echo "
        style_check
        scheme_check_gracket:x
        scheme_run:hw4_4_structs:define-struct
      "
      ;;
    'hw4-data.scm')             ## TEST
      echo "
        style_check
        scheme_check_gracket:x
        scheme_run:hw4_5_data:define-data
      "
      ;;
    'homework4.scm')    ## TEST
      echo "
        style_check
        scheme_check_gracket:x
        scheme_run:hw4_1_memo:memoized-factorial:opt
        scheme_run:hw4_2_lazy-lists:lazy-cons:opt
        scheme_gen_and_run:hw4_3_read-words:read-words:task,sp,t,s,n,g,x,x,x,x,x:opt
        scheme_run:hw4_4_structs:define-struct:opt
        scheme_run:hw4_5_data:define-data:opt
      "
      ;;
    'homework4.rkt')    ## TEST
      missnamed_tests_for 'homework4.scm'
      ;;
    'HOMEWORK4.scm')    ## TEST
      missnamed_tests_for 'homework4.scm'
      ;;
    'homework_4.scm')   ## TEST
      missnamed_tests_for 'homework4.scm'
      ;;
    '1.rkt')            ## TEST
      missnamed_tests_for 'homework4.scm'
      ;;
    '2.rkt')            ## TEST
      missnamed_tests_for 'homework4.scm'
      ;;
    '3.rkt')            ## TEST
      missnamed_tests_for 'homework4.scm'
      ;;
    '4.rkt')            ## TEST
      missnamed_tests_for 'homework4.scm'
      ;;
    '5.rkt')            ## TEST
      missnamed_tests_for 'homework4.scm'
      ;;
    '4 homework.scm')   ## TEST
      missnamed_tests_for 'homework4.scm'
      ;;
    'дз4.rkt')          ## TEST
      missnamed_tests_for 'homework4.scm'
      ;;
    'homework4.rkt.rkt')## TEST
      missnamed_tests_for 'homework4.scm'
      ;;
    'homework4.scm~')   ## TEST
      echo "
        unknown_file:return
      "
      ;;
    'homework3.scm.url')## TEST
      echo "
        unknown_file:return
      "
      ;;
    'port.txt')         ## TEST
      echo "
        unknown_file:return
      "
      ;;
    'derivative.txt')   ## TEST
      echo "
        unknown_file:return
      "
      ;;
    'homework4.txt')    ## TEST
      echo "
        unknown_file:return
      "
      ;;
    'homework5.txt')    ## TEST
      echo "
        unknown_file:return
      "
      ;;
    'homework6.txt')    ## TEST
      echo "
        unknown_file:return
      "
      ;;
    'searchlist.txt')   ## TEST
      echo "
        unknown_file:return
      "
      ;;
    'fibstr.txt')       ## TEST
      echo "
        unknown_file:return
      "
      ;;
    'wcount.txt')       ## TEST
      echo "
        unknown_file:return
      "
      ;;
    'concat.txt')       ## TEST
      echo "
        unknown_file:return
      "
      ;;
    'Безымянный3.png')  ## TEST
      echo "
        unknown_file:forward
      "
      ;;
    'image.png')        ## TEST
      echo "
        unknown_file:return
      "
      ;;
    'image(1).png')     ## TEST
      echo "
        unknown_file:return
      "
      ;;
    'ib-lab5-report.md')        ## TEST
      echo "
        style_check
        markdown_gen
      "
      ;;
    'ib-lab5-report@2023.md')   ## TEST
      echo "
        style_check
        markdown_gen
      "
      ;;
    '2024-ib/lab5.md')   ## TEST
      echo "
        style_check
        markdown_gen
      "
      ;;
    'homework5.scm')    ## TEST
      local NI=feature-nested-if
      local BC=feature-break-continue
      echo "
        style_check
        scheme_check_gracket:x
        scheme_run:hw5_base:interpret
        scheme_run:hw5_if-else:feature-if-else:opt
        scheme_run:hw5_nested-if:$NI:opt
        scheme_run:hw5_nested-if-else:feature-if-else+$NI:opt
        scheme_run:hw5_while-loop:feature-while-loop:opt
        scheme_run:hw5_while-loop-nested:feature-while-loop+$NI:opt
        scheme_run:hw5_repeat-loop:feature-repeat-loop:opt
        scheme_run:hw5_repeat-loop-nested:feature-repeat-loop+$NI:opt
        scheme_run:hw5_for-loop:feature-for-loop:opt
        scheme_run:hw5_while-break-continue:feature-while-loop+$BC:opt
        scheme_run:hw5_repeat-break-continue:feature-repeat-loop+$BC:opt
        scheme_run:hw5_for-break-continue:feature-for-loop+$BC:opt
        scheme_run:hw5_switch-case:feature-switch-case:opt
        scheme_run:hw5_hi-level:feature-hi-level:opt
        scheme_run:hw5_tail-call:feature-tail-call:opt
        scheme_run:hw5_global:feature-global:opt
      "
      ;;
    'homework5.rkt')    ## TEST
      missnamed_tests_for 'homework5.scm'
      ;;
    'homework[5].scm')  ## TEST
      missnamed_tests_for 'homework5.scm'
      ;;
    '1.scm')            ## TEST
      missnamed_tests_for 'homework5.scm'
      ;;
    'homework5 .rkt')   ## TEST
      missnamed_tests_for 'homework5.scm'
      ;;
    'ib-rk2-report.md')        ## TEST
      echo "
        style_check
        markdown_gen
      "
      ;;
    'ib-lab6-report.md')        ## TEST
      echo "
        style_check
        markdown_gen
      "
      ;;
    'ib-lab6-report@2023.md')   ## TEST
      echo "
        style_check
        markdown_gen
      "
      ;;
    '2024-ib/lab6.md')   ## TEST
      echo "
        style_check
        markdown_gen
      "
      ;;
    'homework6.scm')    ## TEST
      echo "
        style_check
        scheme_check_gracket:x
        scheme_run:hw6_tokenize:tokenize
        scheme_run:hw6_parse:tokenize+parse:opt
        scheme_run:hw6_compile:tokenize+parse+tree->scheme:opt
      "
      ;;
    'homework6.rkt')    ## TEST
      missnamed_tests_for 'homework6.scm'
      ;;
    'дз6.rkt')          ## TEST
      missnamed_tests_for 'homework6.scm'
      ;;
    'homework6(1).rkt') ## TEST
      missnamed_tests_for 'homework6.scm'
      ;;
    'ib-lab7-report.md')        ## TEST
      echo "
        style_check
        markdown_gen
      "
      ;;
    'ib-lab7-report@2023.md')   ## TEST
      echo "
        style_check
        markdown_gen
      "
      ;;
    '2024-ib/lab7.md')   ## TEST
      echo "
        style_check
        markdown_gen
      "
      ;;
    'hw7-report.md')        ## TEST
      echo "
        style_check
        markdown_gen
      "
      ;;
    'hw7-report@2023.md')   ## TEST
      echo "
        style_check
        markdown_gen
      "
      ;;
    '2024-ib/hw7.md')   ## TEST
      echo "
        style_check
        markdown_gen
      "
      ;;
    'ib-rk3-report.md')        ## TEST
      echo "
        style_check
        markdown_gen
      "
      ;;
    'ib-rk3-report@2023.md')        ## TEST
      echo "
        style_check
        markdown_gen
      "
      ;;
    '2024-ib/rk3.md')        ## TEST
      echo "
        style_check
        markdown_gen
      "
      ;;
    2025/ib/lab?.md)   ## TEST
      echo "
        style_check:report_header
        markdown_gen
      "
      ;;
    2025/ib/hw7.md)   ## TEST
      echo "
        style_check:report_header
        markdown_gen
      "
      ;;
    2025/ib/rk3.md)    ## TEST
      echo "
        style_check:report_header
        markdown_gen
      "
      ;;
    2025/fp/lab?.md)   ## TEST
      echo "
        style_check
        markdown_gen
      "
      ;;
    2025/fp/lab?[ab].md)   ## TEST
      echo "
        style_check
        markdown_gen
      "
      ;;
  esac
}


tests_for_dm_1mod() {
  # Комментарии "## TEST" обязательны, по ним грепаются имена тестов
  case "$1" in
    'qsort.go')         ## TEST
      echo "
        go_safe_apis:for_unit_test
        dm_demo_run
        dm_gen_unit_test_go:qsort:r5,r10,r100,r1000
        dm_gen_unit_test_go:qsort:f5,f10,f100,f1000
        dm_gen_unit_test_go:qsort:s5,s10,s100,s1000
        dm_gen_unit_test_go:qsort:s1,s5,s10,s100,s1000,s5000,x,x,x,x
      "
      ;;
    '2024-dm/hsort.go')         ## TEST
      echo "
        go_safe_apis:for_unit_test
        dm_demo_run
        dm_gen_unit_test_go:hsort:r5,r10,r100,r1000
        dm_gen_unit_test_go:hsort:f5,f10,f100,f1000
        dm_gen_unit_test_go:hsort:s5,s10,s100,s1000
        dm_gen_unit_test_go:hsort:s1,s5,s10,s100,s1000,s5000,x,x,x,x
      "
      ;;
    '2025/dm/msort.go')         ## TEST
      echo "
        go_safe_apis:for_unit_test
        dm_demo_run
        dm_gen_unit_test_go:qssort:r5,r10,r100,r1000
        dm_gen_unit_test_go:qssort:f5,f10,f100,f1000
        dm_gen_unit_test_go:qssort:s5,s10,s100,s1000
        dm_gen_unit_test_go:qssort:s1,s5,s10,s100,s1000,s5000,x,x,x,x
      "
      ;;
    'quicksort.go')     ## TEST
      missnamed_tests_for 'qsort.go'
      ;;
    'q-sort.go')        ## TEST
      missnamed_tests_for 'qsort.go'
      ;;
    'qs.go')            ## TEST
      missnamed_tests_for 'qsort.go'
      ;;
    'gsort.go')         ## TEST
      missnamed_tests_for 'qsort.go'
      ;;
    'utf8.go')          ## TEST
      echo "
        go_safe_apis:for_unit_test
        dm_demo_run
        dm_gen_unit_test_go:utf8:0,1,1,1,1,1,1,1,1,1,1,2,2,2,2,10,20,30,40,50
        style_check
      "
      ;;
    'utf.go')           ## TEST
      missnamed_tests_for 'utf8.go'
      ;;
    'add.go')           ## TEST
      echo "
        go_safe_apis:for_unit_test
        dm_demo_run
        dm_gen_unit_test_go:add:1/2,1/2,1/2,2/2,2/2,2/2,3/2,3/2,3/2,9/2,9/2,9/2
        dm_gen_unit_test_go:add:1/3,1/3,1/3,2/3,2/3,2/3,3/3,3/3,3/3,9/3,9/3,9/3
        dm_gen_unit_test_go:add:1/9,1/9,1/9,2/9,2/9,2/9,3/9,3/9,3/9,9/9,9/9,9/9
        dm_gen_unit_test_go:add:1/m,1/m,1/m,2/m,2/m,2/m,3/m,3/m,3/m,9/m,9/m,9/m
        dm_gen_unit_test_go:add:1,1,1,2,2,2,3,3,3,9,9,9
      "
      ;;
    'gauss.go')         ## TEST
      echo "
        go_safe_apis:for_run
        dm_gen_and_run::task
        dm_gen_and_run::1+,1-,1,1,2+,2-,2,2,3+,3-,3,3
        dm_gen_and_run::4+,4-,4,4,5+,5-,5,5,x,x,x,x,x,x
        style_check
      "
      ;;
    'gauss (3).go')     ## TEST
      missnamed_tests_for 'gauss.go'
      ;;
    'polish.go')        ## TEST
      echo "
        go_safe_apis:for_run
        dm_gen_and_run::task,0
        dm_gen_and_run::1j,1j,1j,3j,3j,3j,5j,5j,5j,10j,10j,10j,15j,15j
        dm_gen_and_run::1s,1s,1s,3s,3s,3s,5s,5s,5s,10s,10s,10s,15s,15s
        dm_gen_and_run::1,1,1,3,3,3,5,5,5,10,10,10,15,15
        dm_gen_and_run::20,30,x,x,x,x,x
        style_check
      "
      ;;
    'econom.go')        ## TEST
      echo "
        go_safe_apis:for_run
        dm_gen_and_run::t1,t2,t3,t4,t5,t6,t7,t8,0,1,1,1
        dm_gen_and_run::2-,2+,2,2,3-,3+,3,3,5-,5+,5,5
        dm_gen_and_run::7-,7+,7,7,10-,10+,10,10,15-,15+,15,15
        dm_gen_and_run::o7,o7,o7,o7,o7,o10,o10,o20,o20,o20+,o20-
        dm_gen_and_run::20,20,20,20,x,x,x,x,x
        style_check
      "
      ;;
    'lex.go')           ## TEST
      echo "
        go_safe_apis:for_unit_test
        dm_demo_run
        dm_gen_unit_test_go:lex:task,1,1,1,1,2,2,2,2,5,10,20,50
        dm_gen_unit_test_go:lex:1,100,200,500,100,x,x,x,x,x,x,x
      "
      ;;
    '2024-dm/lex.go')           ## TEST
      echo "
        go_safe_apis:for_unit_test
        dm_demo_run
        dm_gen_unit_test_go:lex:task,1,1,1,1,2,2,2,2,5,10,20,50
        dm_gen_unit_test_go:lex:1,100,200,500,100,x,x,x,x,x,x,x
        dm_gen_unit_test_go:lex_assoc:sl,sl,avl,avl,x,x,x,x
      "
      ;;
    'lexer.go')         ## TEST
      missnamed_tests_for 'lex.go'
      ;;
    'arith.go')         ## TEST
      echo "
        go_safe_apis:for_unit_test
        dm_gen_unit_test_go:arith:ok,err
        dm_gen_unit_test_go:arith:ok,err
        dm_gen_unit_test_go:arith:ok,err
        dm_gen_unit_test_go:arith:ok,err
        dm_arith_special_test:ok,err
        dm_arith_special_test:ok,err
        dm_arith_special_test:ok,err
        dm_arith_special_test:ok,err
      "
      ;;
    'main.go')          ## TEST
      echo "
        unknown_file:forward
      "
      ;;
    '2024-dm/m1-exam.go') ## TEST
      tests_for "2024-dm/m1-exam-$VARIANT.go"
      ;;
    '2024-dm/m1-exam-z0-test.go') ## TEST
      echo "
        unknown_file:return
      "
      ;;
    '2024-dm/m1-exam-z1.go') ## TEST
      echo "
        go_safe_apis:for_unit_test
        dm_gen_unit_test_go:chan_merge_sort:=1,r=2,f=2,s=2,r=3,f=3,s=3
        dm_gen_unit_test_go:chan_merge_sort:r=5,f=5,s=5,r=10,f=10,s=10
        dm_gen_unit_test_go:chan_merge_sort:r100,r500,r1000,r10000
        dm_gen_unit_test_go:chan_merge_sort:f100,f500,f1000,f10000
        dm_gen_unit_test_go:chan_merge_sort:s100,s500,s1000,s10000
      "
      ;;
    '2024-dm/m1-exam-z2.go') ## TEST
      echo "
        go_safe_apis:for_unit_test
        dm_gen_unit_test_go:chan_merge_seq_sort:=1,r=2,f=2,s=2,r=3,f=3,s=3
        dm_gen_unit_test_go:chan_merge_seq_sort:r=5,f=5,s=5,r=10,f=10,s=10
        dm_gen_unit_test_go:chan_merge_seq_sort:r100,r500,r1000,r10000
        dm_gen_unit_test_go:chan_merge_seq_sort:f100,f500,f1000,f10000
        dm_gen_unit_test_go:chan_merge_seq_sort:s100,s500,s1000,s10000
      "
      ;;
    '2024-dm/m1-exam-z3.go') ## TEST
      echo "
        go_safe_apis:for_unit_test
        go_merge_seq_sync_only
        dm_gen_unit_test_go:chan_merge_seq_sort:=1,r=2,f=2,s=2,r=3,f=3,s=3
        dm_gen_unit_test_go:chan_merge_seq_sort:r=5,f=5,s=5,r=10,f=10,s=10
        dm_gen_unit_test_go:chan_merge_seq_sort:r100,r500,r1000,r10000
        dm_gen_unit_test_go:chan_merge_seq_sort:f100,f500,f1000,f10000
        dm_gen_unit_test_go:chan_merge_seq_sort:s100,s500,s1000,s10000
      "
      ;;
    '2024-dm/m1-exam-z4.go') ## TEST
      echo "
        go_safe_apis:for_unit_test
        dm_gen_unit_test_go:chan_merge_floats:3/10,3/3,3/10,10/10,10/100,x,x,x
        dm_gen_unit_test_go:chan_merge_floats:3/10,3/3,3/10,10/10,10/100,x,x,x
        dm_gen_unit_test_go:chan_merge_floats:3/10,3/3,3/10,10/10,10/100,x,x,x
        style_check
      "
      ;;
    '2024-dm/m1-exam-z5.go') ## TEST
      echo "
        go_safe_apis:for_unit_test
        dm_gen_unit_test_go:chan_prio_queue:1,2,3,10,20,100,x,x,x,x,x,x
        dm_gen_unit_test_go:chan_prio_queue:1,2,3,10,20,100,x,x,x,x,x,x
        dm_gen_unit_test_go:chan_prio_queue:1,2,3,10,20,100,x,x,x,x,x,x
        style_check
      "
      ;;
    '2025/dm/m1-defence.go') ## TEST
      tests_for "2025/dm/m1-defence-$VARIANT.go"
      ;;
    '2025/dm/m1-defence-z0-test.go') ## TEST
      echo "
        unknown_file:return
      "
      ;;
    '2025/dm/m1-defence-z1.go') ## TEST
      echo "
        go_safe_apis:for_unit_test
        dm_gen_unit_test_go:chan_merge_sort:=1,r=2,f=2,s=2,r=3,f=3,s=3
        dm_gen_unit_test_go:chan_merge_sort:r=5,f=5,s=5,r=10,f=10,s=10
        dm_gen_unit_test_go:chan_merge_sort:r100,r500,r1000,r10000
        dm_gen_unit_test_go:chan_merge_sort:f100,f500,f1000,f10000
        dm_gen_unit_test_go:chan_merge_sort:s100,s500,s1000,s10000
        style_check
      "
      ;;
    '2025/dm/m1-defence-z2.go') ## TEST
      echo "
        go_safe_apis:for_unit_test
        go_merge_seq_sync_only
        dm_gen_unit_test_go:chan_merge_seq_sort:=1,r=2,f=2,s=2,r=3,f=3,s=3
        dm_gen_unit_test_go:chan_merge_seq_sort:r=5,f=5,s=5,r=10,f=10,s=10
        dm_gen_unit_test_go:chan_merge_seq_sort:r100,r500,r1000,r10000
        dm_gen_unit_test_go:chan_merge_seq_sort:f100,f500,f1000,f10000
        dm_gen_unit_test_go:chan_merge_seq_sort:s100,s500,s1000,s10000
      "
      ;;
    '2025/dm/m1-defence-z3.go') ## TEST
      echo "
        go_safe_apis:for_unit_test
        dm_gen_unit_test_go:chan_prio_queue:1,2,3,10,20,100,x,x,x,x,x,x
        dm_gen_unit_test_go:chan_prio_queue:1,2,3,10,20,100,x,x,x,x,x,x
        dm_gen_unit_test_go:chan_prio_queue:1,2,3,10,20,100,x,x,x,x,x,x
        style_check
      "
      ;;
    '2025/dm/m1-defence-z4.go') ## TEST
      echo "
        go_safe_apis:for_unit_test
        dm_gen_unit_test_go:chan_merge_floats:3/10,3/3,3/10,10/10,10/100,x,x,x
        dm_gen_unit_test_go:chan_merge_floats:3/10,3/3,3/10,10/10,10/100,x,x,x
        dm_gen_unit_test_go:chan_merge_floats:3/10,3/3,3/10,10/10,10/100,x,x,x
        style_check
      "
      ;;
    '2025/dm/m1-defence-z5.go') ## TEST
      echo "
        go_safe_apis:for_unit_test
        dm_gen_unit_test_go:chan_prio_queue:1,2,3,10,20,100,x,x,x,x,x,x
        dm_gen_unit_test_go:chan_prio_queue:1,2,3,10,20,100,x,x,x,x,x,x
        dm_gen_unit_test_go:chan_prio_queue:1,2,3,10,20,100,x,x,x,x,x,x
        style_check
      "
      ;;
    '2026/dm/msort.go')         ## TEST
      echo "
        go_safe_apis:for_unit_test
        dm_demo_run
        dm_gen_unit_test_go:qssort:r5,r10,r100,r1000
        dm_gen_unit_test_go:qssort:f5,f10,f100,f1000
        dm_gen_unit_test_go:qssort:s5,s10,s100,s1000
        dm_gen_unit_test_go:qssort:s1,s5,s10,s100,s1000,s5000,x,x,x,x
      "
      ;;
  esac
}


nseq() {
  if [[ "$2" = "$3" ]]; then
    echo "$1$2"
  else
    echo "$1$2,$(nseq "$1" "$(($2 + 1))" "$3")"
  fi
}


tests_for_dm_2mod() {
  # Комментарии "## TEST" обязательны, по ним грепаются имена тестов
  case "$1" in
    'Dividers.go')      ## TEST
      echo "
        go_safe_apis:for_run
        dm_gen_and_run:,,graph:task,1,2,3,4,5,6,9,12
        dm_gen_and_run:,,graph:42,666,1024,100500,223092870,max
        dm_gen_and_run:,,graph:3940325370,x,x,x,x,x,x,x
      "
      ;;
    'Dividers.java')    ## TEST
      echo "
        dm_gen_and_run:,java,graph:task,1,2,3,4,5,6,9,12
        dm_gen_and_run:,java,graph:42,666,1024,100500,223092870,max
        dm_gen_and_run:,java,graph:3940325370,x,x,x,x,x,x,x
      "
      ;;
    'dividers.go')      ## TEST
      missnamed_tests_for 'Dividers.go'
      ;;
    'dividers.java')    ## TEST
      missnamed_tests_for 'Dividers.java'
      ;;
    'Dividers.cpp')     ## TEST
      echo "
        c_safe_apis
        dm_gen_and_run:,cpp,graph:task,1,2,3,4,5,6,9,12
        dm_gen_and_run:,cpp,graph:42,666,1024,100500,223092870,max
        dm_gen_and_run:,cpp,graph:3940325370,x,x,x,x,x,x,x
        style_check
      "
      ;;
    'Dividers.scm')     ## TEST
      echo "
        dm_gen_and_run:,scm,graph:task,1,2,3,4,5,6,9,12
        dm_gen_and_run:,scm,graph:42,666,1024,100500,223092870,max
        dm_gen_and_run:,scm,graph:3940325370,x,x,x,x,x,x,x
      "
      ;;
    'Mars.go')          ## TEST
      echo "
        go_safe_apis:for_run
        dm_gen_and_run::task
        dm_gen_and_run::3-,3-,3-,4-,4-,4-,4-,5-,5-,5-,5-,6-,6-,6-,10-,10-
        dm_gen_and_run::2+,2+,3+,3-,3,3,3,5+,5-,5,5,5,10+,10-,10,10,10
        dm_gen_and_run::15+,15-,15,15,15,20+,20-,20,20,20,x,x,x,x,x,x
        style_check
      "
      ;;
    'mars.go')          ## TEST
      missnamed_tests_for 'Mars.go'
      ;;
    'mars-1.go')        ## TEST
      missnamed_tests_for 'Mars.go'
      ;;
    'Mars.java')        ## TEST
      echo "
        dm_gen_and_run:,java:task
        dm_gen_and_run:,java:3-,3-,3-,4-,4-,4-,4-,5-,5-,5-,5-,6-,6-,6-,10-,10-
        dm_gen_and_run:,java:2+,2+,3+,3-,3,3,3,5+,5-,5,5,5,10+,10-,10,10,10
        dm_gen_and_run:,java:15+,15-,15,15,15,20+,20-,20,20,20,x,x,x,x,x,x
        style_check
      "
      ;;
    'mars.java')        ## TEST
      missnamed_tests_for 'Mars.java'
      ;;
    'Main.java')       ## TEST
      missnamed_tests_for 'Mars.java'
      ;;
    'Mars.cpp')         ## TEST
      echo "
        c_safe_apis
        dm_gen_and_run:,cpp:task
        dm_gen_and_run:,cpp:3-,3-,3-,4-,4-,4-,4-,5-,5-,5-,5-,6-,6-,6-,10-,10-
        dm_gen_and_run:,cpp:2+,2+,3+,3-,3,3,3,5+,5-,5,5,5,10+,10-,10,10,10
        dm_gen_and_run:,cpp:15+,15-,15,15,15,20+,20-,20,20,20,x,x,x,x,x,x
        style_check
      "
      ;;
    'Mars.scm')         ## TEST
      echo "
        dm_gen_and_run:,scm:task
        dm_gen_and_run:,scm:3-,3-,3-,4-,4-,4-,4-,5-,5-,5-,5-,6-,6-,6-,10-,10-
        dm_gen_and_run:,scm:2+,2+,3+,3-,3,3,3,5+,5-,5,5,5,10+,10-,10,10,10
        dm_gen_and_run:,scm:15+,15-,15,15,15,20+,20-,20,20,20,x,x,x,x,x,x
        style_check
      "
      ;;
    'MaxComponent.go')  ## TEST
      echo "
        go_safe_apis:for_run
        dm_gen_and_run:,go,graph:task
        dm_gen_and_run:,go,graph:10/1,10/10,10/100
        dm_gen_and_run:,go,graph:30/10,30/30,30/100
        dm_gen_and_run:,go,graph:100/10,100/100,100/1000
        dm_gen_and_run:,go,graph:1e3/1e3,1e4/1e4,1e5/1e5,3e5/3e5
        dm_gen_and_run:,go,graph:x,x,x,x,x,x,x
        style_check
      "
      ;;
    'MaxComponent.java')## TEST
      echo "
        dm_gen_and_run:,java,graph:task
        dm_gen_and_run:,java,graph:10/1,10/10,10/100
        dm_gen_and_run:,java,graph:30/10,30/30,30/100
        dm_gen_and_run:,java,graph:100/10,100/100,100/1000
        dm_gen_and_run:,java,graph:1e3/1e3,1e4/1e4,1e5/1e5,3e5/3e5
        dm_gen_and_run:,java,graph:x,x,x,x,x,x,x
        style_check
      "
      ;;
    'MaxComponent.cpp') ## TEST
      echo "
        c_safe_apis
        dm_gen_and_run:,cpp,graph:task
        dm_gen_and_run:,cpp,graph:10/1,10/10,10/100
        dm_gen_and_run:,cpp,graph:30/10,30/30,30/100
        dm_gen_and_run:,cpp,graph:100/10,100/100,100/1000
        dm_gen_and_run:,cpp,graph:1e3/1e3,1e4/1e4,1e5/1e5,3e5/3e5
        dm_gen_and_run:,cpp,graph:x,x,x,x,x,x,x
        style_check
      "
      ;;
    'MaxComponent.scm') ## TEST
      echo "
        dm_gen_and_run:,scm,graph:task
        dm_gen_and_run:,scm,graph:10/1,10/10,10/100
        dm_gen_and_run:,scm,graph:30/10,30/30,30/100
        dm_gen_and_run:,scm,graph:100/10,100/100,100/1000
        dm_gen_and_run:,scm,graph:1e3/1e3,1e4/1e4,1e5/1e5,3e5/3e5
        dm_gen_and_run:,scm,graph:x,x,x,x,x,x,x
        style_check
      "
      ;;
    'MaxComponent (1).go') ## TEST
      missnamed_tests_for 'MaxComponent.go'
      ;;
    'Maxcomponent.cpp')    ## TEST
      missnamed_tests_for 'MaxComponent.cpp'
      ;;
    'components.java')  ## TEST
      echo "
        dm_gen_and_run:components,java:task
        dm_gen_and_run:components,java:10/1,10/10,10/100
        dm_gen_and_run:components,java:30/10,30/30,30/100
        dm_gen_and_run:components,java:100/10,100/100,100/1000
        dm_gen_and_run:components,java:1e3/1e3,1e4/1e4,1e5/1e5,3e5/3e5
        dm_gen_and_run:components,java:x,x,x,x,x,x,x
      "
      missnamed_tests_for \
        'Я_решил_несуществующую_задачу_и_вынудил_преподавателя_написать_тест.java'
      missnamed_tests_for 'И_мне_за_это_стыдно.java'
      ;;
    'CompSet.java')     ## TEST
      missnamed_tests_for 'components.java'
      ;;
    'BridgeNum.go')     ## TEST
      echo "
        go_safe_apis:for_run
        dm_gen_and_run:,go:task
        dm_gen_and_run:,go:10/1,10/10,10/100
        dm_gen_and_run:,go:30/10,30/30,30/100
        dm_gen_and_run:,go:100/10,100/100,100/1000
        dm_gen_and_run:,go:1e3/1e3,1e4/1e4,1e5/1e5,3e5/3e5
        dm_gen_and_run:,go:x,x,x,x,x,x,x
        style_check
      "
      ;;
    'BridgeNum.java')   ## TEST
      echo "
        dm_gen_and_run:,java:task
        dm_gen_and_run:,java:10/1,10/10,10/100
        dm_gen_and_run:,java:30/10,30/30,30/100
        dm_gen_and_run:,java:100/10,100/100,100/1000
        dm_gen_and_run:,java:1e3/1e3,1e4/1e4,1e5/1e5,3e5/3e5
        dm_gen_and_run:,java:x,x,x,x,x,x,x
        style_check
      "
      ;;
    'BridgeNum.cpp')    ## TEST
      echo "
        c_safe_apis
        dm_gen_and_run:,cpp:task
        dm_gen_and_run:,cpp:10/1,10/10,10/100
        dm_gen_and_run:,cpp:30/10,30/30,30/100
        dm_gen_and_run:,cpp:100/10,100/100,100/1000
        dm_gen_and_run:,cpp:1e3/1e3,1e4/1e4,1e5/1e5,3e5/3e5
        dm_gen_and_run:,cpp:x,x,x,x,x,x,x
        style_check
      "
      ;;
    'BridgeNum.scm')    ## TEST
      echo "
        dm_gen_and_run:,scm:task
        dm_gen_and_run:,scm:10/1,10/10,10/100
        dm_gen_and_run:,scm:30/10,30/30,30/100
        dm_gen_and_run:,scm:100/10,100/100,100/1000
        dm_gen_and_run:,scm:1e3/1e3,1e4/1e4,1e5/1e5,3e5/3e5
        dm_gen_and_run:,scm:x,x,x,x,x,x,x
        style_check
      "
      ;;
    'EqDist.go')        ## TEST
      echo "
        go_safe_apis:for_run
        dm_gen_and_run:,go:10/10+,10/10-,10/10,10/10,10/10
        dm_gen_and_run:,go:10/20+,10/20-,10/20,10/20,10/20
        dm_gen_and_run:,go:30/30+,30/30-,30/30,30/30,30/30
        dm_gen_and_run:,go:100/100+,100/100-,100/100,100/100,100/100
        dm_gen_and_run:,go:1e3/1e3+,1e3/1e3-,1e3/1e3,1e3/1e3,1e3/1e3
        dm_gen_and_run:,go:1e4/1e4+,1e4/1e4-,1e4/1e4,1e4/1e4,1e4/1e4
        dm_gen_and_run:,go:1e5/3e5+,1e5/3e5-,1e5/3e5,1e5/3e5,1e5/3e5
        dm_gen_and_run:,go:x+,x-,x,x,x
      "
      ;;
    'EqDist.java')      ## TEST
      echo "
        dm_gen_and_run:,java:10/10+,10/10-,10/10,10/10,10/10
        dm_gen_and_run:,java:10/20+,10/20-,10/20,10/20,10/20
        dm_gen_and_run:,java:30/30+,30/30-,30/30,30/30,30/30
        dm_gen_and_run:,java:100/100+,100/100-,100/100,100/100,100/100
        dm_gen_and_run:,java:1e3/1e3+,1e3/1e3-,1e3/1e3,1e3/1e3,1e3/1e3
        dm_gen_and_run:,java:1e4/1e4+,1e4/1e4-,1e4/1e4,1e4/1e4,1e4/1e4
        dm_gen_and_run:,java:1e5/3e5+,1e5/3e5-,1e5/3e5,1e5/3e5,1e5/3e5
        dm_gen_and_run:,java:x+,x-,x,x,x
      "
      ;;
    'EqDist.cpp')       ## TEST
      echo "
        c_safe_apis
        dm_gen_and_run:,cpp:10/10+,10/10-,10/10,10/10,10/10
        dm_gen_and_run:,cpp:10/20+,10/20-,10/20,10/20,10/20
        dm_gen_and_run:,cpp:30/30+,30/30-,30/30,30/30,30/30
        dm_gen_and_run:,cpp:100/100+,100/100-,100/100,100/100,100/100
        dm_gen_and_run:,cpp:1e3/1e3+,1e3/1e3-,1e3/1e3,1e3/1e3,1e3/1e3
        dm_gen_and_run:,cpp:1e4/1e4+,1e4/1e4-,1e4/1e4,1e4/1e4,1e4/1e4
        dm_gen_and_run:,cpp:1e5/3e5+,1e5/3e5-,1e5/3e5,1e5/3e5,1e5/3e5
        dm_gen_and_run:,cpp:x+,x-,x,x,x
      "
      ;;
    'EqDist.scm')       ## TEST
      echo "
        dm_gen_and_run:,scm:10/10+,10/10-,10/10,10/10,10/10
        dm_gen_and_run:,scm:10/20+,10/20-,10/20,10/20,10/20
        dm_gen_and_run:,scm:30/30+,30/30-,30/30,30/30,30/30
        dm_gen_and_run:,scm:100/100+,100/100-,100/100,100/100,100/100
        dm_gen_and_run:,scm:1e3/1e3+,1e3/1e3-,1e3/1e3,1e3/1e3,1e3/1e3
        dm_gen_and_run:,scm:1e4/1e4+,1e4/1e4-,1e4/1e4,1e4/1e4,1e4/1e4
        dm_gen_and_run:,scm:1e5/3e5+,1e5/3e5-,1e5/3e5,1e5/3e5,1e5/3e5
        dm_gen_and_run:,scm:x+,x-,x,x,x
      "
      ;;
    'Kruskal.go')       ## TEST
      echo "
        go_safe_apis:for_run
        dm_gen_and_run:,go:task
        dm_gen_and_run:,go:2,5,10,20,50,100,200,500,1000
        dm_gen_and_run:,go:x,x,x,x,x,x,x
        style_check
      "
      ;;
    'Kruskal.java')     ## TEST
      echo "
        dm_gen_and_run:,java:task
        dm_gen_and_run:,java:2,5,10,20,50,100,200,500,1000
        dm_gen_and_run:,java:x,x,x,x,x,x,x
        style_check
      "
      ;;
    'Kruskal.cpp')      ## TEST
      echo "
        c_safe_apis
        dm_gen_and_run:,cpp:task
        dm_gen_and_run:,cpp:2,5,10,20,50,100,200,500,1000
        dm_gen_and_run:,cpp:x,x,x,x,x,x,x
        style_check
      "
      ;;
    'Kruskal.scm')      ## TEST
      echo "
        dm_gen_and_run:,scm:task
        dm_gen_and_run:,scm:2,5,10,20,50,100,200,500,1000
        dm_gen_and_run:,scm:x,x,x,x,x,x,x
        style_check
      "
      ;;
    'kruskal.go')       ## TEST
      missnamed_tests_for 'Kruskal.go'
      ;;
    'Prim.go')          ## TEST
      echo "
        go_safe_apis:for_run
        dm_gen_and_run:,go:task
        dm_gen_and_run:,go:5/5,10/10,10/45,1e2/1e2,1e2/1e3,1e3/1e3
        dm_gen_and_run:,go:20/100,1e3/1e4,1e4/1e5,1e5/1e5
        dm_gen_and_run:,go:x,x,x,x,x,x,x
        style_check
      "
      ;;
    'Prim.java')        ## TEST
      echo "
        dm_gen_and_run:,java:task
        dm_gen_and_run:,java:5/5,10/10,10/45,1e2/1e2,1e2/1e3,1e3/1e3
        dm_gen_and_run:,java:20/100,1e3/1e4,1e4/1e5,1e5/1e5
        dm_gen_and_run:,java:x,x,x,x,x,x,x
        style_check
      "
      ;;
    'Prim.cpp')         ## TEST
      echo "
        c_safe_apis
        dm_gen_and_run:,cpp:task
        dm_gen_and_run:,cpp:5/5,10/10,10/45,1e2/1e2,1e2/1e3,1e3/1e3
        dm_gen_and_run:,cpp:20/100,1e3/1e4,1e4/1e5,1e5/1e5
        dm_gen_and_run:,cpp:x,x,x,x,x,x,x
        style_check
      "
      ;;
    'Prim.scm')         ## TEST
      echo "
        dm_gen_and_run:,scm:task
        dm_gen_and_run:,scm:5/5,10/10,10/45,1e2/1e2,1e2/1e3,1e3/1e3
        dm_gen_and_run:,scm:20/100,1e3/1e4,1e4/1e5,1e5/1e5
        dm_gen_and_run:,scm:x,x,x,x,x,x,x
        style_check
      "
      ;;
    'prim.go')          ## TEST
      missnamed_tests_for 'Prim.go'
      ;;
    'GraphBase.go')     ## TEST
      echo "
        go_safe_apis:for_run
        dm_gen_and_run:,go:task
        dm_gen_and_run:,go:5/5,7/7,7/10,7/15,10/0,10/3,10/10,10/30
        dm_gen_and_run:,go:100/100,100/200,100/1e3,1e3/1e4,1e4/1e4
        dm_gen_and_run:,go:x,x,x,x,x,x,x
        style_check
      "
      ;;
    'GraphBase.java')   ## TEST
      echo "
        dm_gen_and_run:,java:task
        dm_gen_and_run:,java:5/5,7/7,7/10,7/15,10/0,10/3,10/10,10/30
        dm_gen_and_run:,java:100/100,100/200,100/1e3,1e3/1e4,1e4/1e4
        dm_gen_and_run:,java:x,x,x,x,x,x,x
        style_check
      "
      ;;
    'GraphBase.cpp')   ## TEST
      echo "
        c_safe_apis
        dm_gen_and_run:,cpp:task
        dm_gen_and_run:,cpp:5/5,7/7,7/10,7/15,10/0,10/3,10/10,10/30
        dm_gen_and_run:,cpp:100/100,100/200,100/1e3,1e3/1e4,1e4/1e4
        dm_gen_and_run:,cpp:x,x,x,x,x,x,x
        style_check
      "
      ;;
    'GraphBase.scm')   ## TEST
      echo "
        dm_gen_and_run:,scm:task
        dm_gen_and_run:,scm:5/5,7/7,7/10,7/15,10/0,10/3,10/10,10/30
        dm_gen_and_run:,scm:100/100,100/200,100/1e3,1e3/1e4,1e4/1e4
        dm_gen_and_run:,scm:x,x,x,x,x,x,x
        style_check
      "
      ;;
    'graphBase.go')     ## TEST
      missnamed_tests_for 'GraphBase.go'
      ;;
    'Modules.go')       ## TEST
      echo "
        go_safe_apis:for_run
        dm_gen_and_run:skor-test,go:$(nseq Modules/ 1 5)
        dm_gen_and_run:skor-test,go:$(nseq Modules/ 6 10)
        dm_gen_and_run:skor-test,go:$(nseq Modules/ 11 15)
        dm_gen_and_run:skor-test,go:$(nseq Modules/ 16 20)
        dm_gen_and_run:skor-test,go:$(nseq Modules/ 21 25)
        dm_gen_and_run:skor-test,go:$(nseq Modules/ 26 30)
        dm_gen_and_run:skor-test,go:$(nseq Modules/ 31 35)
        dm_gen_and_run:skor-test,go:$(nseq Modules/ 36 40)
        dm_gen_and_run:skor-test,go:$(nseq Modules/ 41 45)
        dm_gen_and_run:skor-test,go:$(nseq Modules/ 46 50)
        dm_gen_and_run:skor-test,go:$(nseq Modules/ 51 55)
        dm_gen_and_run:skor-test,go:$(nseq Modules/ 56 60)
        dm_gen_and_run:skor-test,go:$(nseq Modules/ 61 65)
        dm_gen_and_run:skor-test,go:$(nseq Modules/ 66 70)
        dm_gen_and_run:skor-test,go:$(nseq Modules/ 71 75)
        dm_gen_and_run:skor-test,go:$(nseq Modules/ 76 80)
        dm_gen_and_run:skor-test,go:$(nseq Modules/ 81 85)
        dm_gen_and_run:skor-test,go:$(nseq Modules/ 86 90)
        dm_gen_and_run:skor-test,go:$(nseq Modules/ 91 95)
        dm_gen_and_run:skor-test,go:$(nseq Modules/ 96 100)
      "
      ;;
    'Modules.java')     ## TEST
      echo "
        dm_gen_and_run:skor-test,java:$(nseq Modules/ 1 5)
        dm_gen_and_run:skor-test,java:$(nseq Modules/ 6 10)
        dm_gen_and_run:skor-test,java:$(nseq Modules/ 11 15)
        dm_gen_and_run:skor-test,java:$(nseq Modules/ 16 20)
        dm_gen_and_run:skor-test,java:$(nseq Modules/ 21 25)
        dm_gen_and_run:skor-test,java:$(nseq Modules/ 26 30)
        dm_gen_and_run:skor-test,java:$(nseq Modules/ 31 35)
        dm_gen_and_run:skor-test,java:$(nseq Modules/ 36 40)
        dm_gen_and_run:skor-test,java:$(nseq Modules/ 41 45)
        dm_gen_and_run:skor-test,java:$(nseq Modules/ 46 50)
        dm_gen_and_run:skor-test,java:$(nseq Modules/ 51 55)
        dm_gen_and_run:skor-test,java:$(nseq Modules/ 56 60)
        dm_gen_and_run:skor-test,java:$(nseq Modules/ 61 65)
        dm_gen_and_run:skor-test,java:$(nseq Modules/ 66 70)
        dm_gen_and_run:skor-test,java:$(nseq Modules/ 71 75)
        dm_gen_and_run:skor-test,java:$(nseq Modules/ 76 80)
        dm_gen_and_run:skor-test,java:$(nseq Modules/ 81 85)
        dm_gen_and_run:skor-test,java:$(nseq Modules/ 86 90)
        dm_gen_and_run:skor-test,java:$(nseq Modules/ 91 95)
        dm_gen_and_run:skor-test,java:$(nseq Modules/ 96 100)
      "
      ;;
    'Modules.cpp')      ## TEST
      echo "
        c_safe_apis
        dm_gen_and_run:skor-test,cpp:$(nseq Modules/ 1 5)
        dm_gen_and_run:skor-test,cpp:$(nseq Modules/ 6 10)
        dm_gen_and_run:skor-test,cpp:$(nseq Modules/ 11 15)
        dm_gen_and_run:skor-test,cpp:$(nseq Modules/ 16 20)
        dm_gen_and_run:skor-test,cpp:$(nseq Modules/ 21 25)
        dm_gen_and_run:skor-test,cpp:$(nseq Modules/ 26 30)
        dm_gen_and_run:skor-test,cpp:$(nseq Modules/ 31 35)
        dm_gen_and_run:skor-test,cpp:$(nseq Modules/ 36 40)
        dm_gen_and_run:skor-test,cpp:$(nseq Modules/ 41 45)
        dm_gen_and_run:skor-test,cpp:$(nseq Modules/ 46 50)
        dm_gen_and_run:skor-test,cpp:$(nseq Modules/ 51 55)
        dm_gen_and_run:skor-test,cpp:$(nseq Modules/ 56 60)
        dm_gen_and_run:skor-test,cpp:$(nseq Modules/ 61 65)
        dm_gen_and_run:skor-test,cpp:$(nseq Modules/ 66 70)
        dm_gen_and_run:skor-test,cpp:$(nseq Modules/ 71 75)
        dm_gen_and_run:skor-test,cpp:$(nseq Modules/ 76 80)
        dm_gen_and_run:skor-test,cpp:$(nseq Modules/ 81 85)
        dm_gen_and_run:skor-test,cpp:$(nseq Modules/ 86 90)
        dm_gen_and_run:skor-test,cpp:$(nseq Modules/ 91 95)
        dm_gen_and_run:skor-test,cpp:$(nseq Modules/ 96 100)
      "
      ;;
    'Modules.scm')      ## TEST
      echo "
        dm_gen_and_run:skor-test,scm:$(nseq Modules/ 1 5)
        dm_gen_and_run:skor-test,scm:$(nseq Modules/ 6 10)
        dm_gen_and_run:skor-test,scm:$(nseq Modules/ 11 15)
        dm_gen_and_run:skor-test,scm:$(nseq Modules/ 16 20)
        dm_gen_and_run:skor-test,scm:$(nseq Modules/ 21 25)
        dm_gen_and_run:skor-test,scm:$(nseq Modules/ 26 30)
        dm_gen_and_run:skor-test,scm:$(nseq Modules/ 31 35)
        dm_gen_and_run:skor-test,scm:$(nseq Modules/ 36 40)
        dm_gen_and_run:skor-test,scm:$(nseq Modules/ 41 45)
        dm_gen_and_run:skor-test,scm:$(nseq Modules/ 46 50)
        dm_gen_and_run:skor-test,scm:$(nseq Modules/ 51 55)
        dm_gen_and_run:skor-test,scm:$(nseq Modules/ 56 60)
        dm_gen_and_run:skor-test,scm:$(nseq Modules/ 61 65)
        dm_gen_and_run:skor-test,scm:$(nseq Modules/ 66 70)
        dm_gen_and_run:skor-test,scm:$(nseq Modules/ 71 75)
        dm_gen_and_run:skor-test,scm:$(nseq Modules/ 76 80)
        dm_gen_and_run:skor-test,scm:$(nseq Modules/ 81 85)
        dm_gen_and_run:skor-test,scm:$(nseq Modules/ 86 90)
        dm_gen_and_run:skor-test,scm:$(nseq Modules/ 91 95)
        dm_gen_and_run:skor-test,scm:$(nseq Modules/ 96 100)
      "
      ;;
    'Cpm.go')           ## TEST
      echo "
        go_safe_apis:for_run
        dm_gen_and_run:skor-test,go,graph:Cpm/1,Cpm/2,Cpm/3,Cpm/4,Cpm/5
        dm_gen_and_run:skor-test,go,graph:Cpm/6,Cpm/7,Cpm/8,Cpm/9,Cpm/10
        dm_gen_and_run:skor-test,go,graph:Cpm/11,Cpm/12,Cpm/13,Cpm/14,Cpm/15
        dm_gen_and_run:skor-test,go,graph:Cpm/16,Cpm/17,Cpm/18,Cpm/19,Cpm/20
        dm_gen_and_run:skor-test,go,graph:Cpm/21,Cpm/22,Cpm/23,Cpm/24,Cpm/25
        dm_gen_and_run:skor-test,go,graph:Cpm/26
      "
      ;;
    'Cpm.java')         ## TEST
      echo "
        dm_gen_and_run:skor-test,java,graph:Cpm/1,Cpm/2,Cpm/3,Cpm/4,Cpm/5
        dm_gen_and_run:skor-test,java,graph:Cpm/6,Cpm/7,Cpm/8,Cpm/9,Cpm/10
        dm_gen_and_run:skor-test,java,graph:Cpm/11,Cpm/12,Cpm/13,Cpm/14,Cpm/15
        dm_gen_and_run:skor-test,java,graph:Cpm/16,Cpm/17,Cpm/18,Cpm/19,Cpm/20
        dm_gen_and_run:skor-test,java,graph:Cpm/21,Cpm/22,Cpm/23,Cpm/24,Cpm/25
        dm_gen_and_run:skor-test,java,graph:Cpm/26
      "
      ;;
    'Cpm.cpp')          ## TEST
      echo "
        c_safe_apis
        dm_gen_and_run:skor-test,cpp,graph:Cpm/1,Cpm/2,Cpm/3,Cpm/4,Cpm/5
        dm_gen_and_run:skor-test,cpp,graph:Cpm/6,Cpm/7,Cpm/8,Cpm/9,Cpm/10
        dm_gen_and_run:skor-test,cpp,graph:Cpm/11,Cpm/12,Cpm/13,Cpm/14,Cpm/15
        dm_gen_and_run:skor-test,cpp,graph:Cpm/16,Cpm/17,Cpm/18,Cpm/19,Cpm/20
        dm_gen_and_run:skor-test,cpp,graph:Cpm/21,Cpm/22,Cpm/23,Cpm/24,Cpm/25
        dm_gen_and_run:skor-test,cpp,graph:Cpm/26
      "
      ;;
    'Cpm.scm')          ## TEST
      echo "
        dm_gen_and_run:skor-test,scm,graph:Cpm/1,Cpm/2,Cpm/3,Cpm/4,Cpm/5
        dm_gen_and_run:skor-test,scm,graph:Cpm/6,Cpm/7,Cpm/8,Cpm/9,Cpm/10
        dm_gen_and_run:skor-test,scm,graph:Cpm/11,Cpm/12,Cpm/13,Cpm/14,Cpm/15
        dm_gen_and_run:skor-test,scm,graph:Cpm/16,Cpm/17,Cpm/18,Cpm/19,Cpm/20
        dm_gen_and_run:skor-test,scm,graph:Cpm/21,Cpm/22,Cpm/23,Cpm/24,Cpm/25
        dm_gen_and_run:skor-test,scm,graph:Cpm/26
      "
      ;;
    'Cmp.go')           ## TEST
      missnamed_tests_for 'Cpm.go'
      ;;
    'cpm.go')           ## TEST
      missnamed_tests_for 'Cpm.go'
      ;;
    'Loops.go')         ## TEST
      echo "
        go_safe_apis:for_run
        dm_gen_and_run:skor-test,go:$(nseq Loops/ 1 5)
        dm_gen_and_run:skor-test,go:$(nseq Loops/ 6 10)
        dm_gen_and_run:skor-test,go:$(nseq Loops/ 11 15)
        dm_gen_and_run:skor-test,go:$(nseq Loops/ 16 20)
        dm_gen_and_run:skor-test,go:$(nseq Loops/ 21 25)
        dm_gen_and_run:skor-test,go:$(nseq Loops/ 26 30)
        dm_gen_and_run:skor-test,go:$(nseq Loops/ 31 35)
        dm_gen_and_run:skor-test,go:$(nseq Loops/ 36 40)
        dm_gen_and_run:skor-test,go:$(nseq Loops/ 41 45)
        dm_gen_and_run:skor-test,go:$(nseq Loops/ 46 50)
        style_check
      "
      ;;
    'Loops.java')       ## TEST
      echo "
        dm_gen_and_run:skor-test,java:$(nseq Loops/ 1 5)
        dm_gen_and_run:skor-test,java:$(nseq Loops/ 6 10)
        dm_gen_and_run:skor-test,java:$(nseq Loops/ 11 15)
        dm_gen_and_run:skor-test,java:$(nseq Loops/ 16 20)
        dm_gen_and_run:skor-test,java:$(nseq Loops/ 21 25)
        dm_gen_and_run:skor-test,java:$(nseq Loops/ 26 30)
        dm_gen_and_run:skor-test,java:$(nseq Loops/ 31 35)
        dm_gen_and_run:skor-test,java:$(nseq Loops/ 36 40)
        dm_gen_and_run:skor-test,java:$(nseq Loops/ 41 45)
        dm_gen_and_run:skor-test,java:$(nseq Loops/ 46 50)
        style_check
      "
      ;;
    'Loops.cpp')        ## TEST
      echo "
        c_safe_apis
        dm_gen_and_run:skor-test,cpp:$(nseq Loops/ 1 5)
        dm_gen_and_run:skor-test,cpp:$(nseq Loops/ 6 10)
        dm_gen_and_run:skor-test,cpp:$(nseq Loops/ 11 15)
        dm_gen_and_run:skor-test,cpp:$(nseq Loops/ 16 20)
        dm_gen_and_run:skor-test,cpp:$(nseq Loops/ 21 25)
        dm_gen_and_run:skor-test,cpp:$(nseq Loops/ 26 30)
        dm_gen_and_run:skor-test,cpp:$(nseq Loops/ 31 35)
        dm_gen_and_run:skor-test,cpp:$(nseq Loops/ 36 40)
        dm_gen_and_run:skor-test,cpp:$(nseq Loops/ 41 45)
        dm_gen_and_run:skor-test,cpp:$(nseq Loops/ 46 50)
        style_check
      "
      ;;
    'Loops.scm')        ## TEST
      echo "
        dm_gen_and_run:skor-test,scm:$(nseq Loops/ 1 5)
        dm_gen_and_run:skor-test,scm:$(nseq Loops/ 6 10)
        dm_gen_and_run:skor-test,scm:$(nseq Loops/ 11 15)
        dm_gen_and_run:skor-test,scm:$(nseq Loops/ 16 20)
        dm_gen_and_run:skor-test,scm:$(nseq Loops/ 21 25)
        dm_gen_and_run:skor-test,scm:$(nseq Loops/ 26 30)
        dm_gen_and_run:skor-test,scm:$(nseq Loops/ 31 35)
        dm_gen_and_run:skor-test,scm:$(nseq Loops/ 36 40)
        dm_gen_and_run:skor-test,scm:$(nseq Loops/ 41 45)
        dm_gen_and_run:skor-test,scm:$(nseq Loops/ 46 50)
        style_check
      "
      ;;
    'FormulaOrder.go')  ## TEST
      echo "
        go_safe_apis:for_run
        dm_gen_and_run:skor-test,go,formula:$(nseq FormulaOrder/ 1 5)
        dm_gen_and_run:skor-test,go,formula:$(nseq FormulaOrder/ 6 10)
        dm_gen_and_run:skor-test,go,formula:$(nseq FormulaOrder/ 11 15)
        dm_gen_and_run:skor-test,go,formula:$(nseq FormulaOrder/ 16 20)
        dm_gen_and_run:skor-test,go,formula:$(nseq FormulaOrder/ 21 25)
        dm_gen_and_run:skor-test,go,formula:$(nseq FormulaOrder/ 26 30)
        dm_gen_and_run:skor-test,go,formula:$(nseq FormulaOrder/ 31 35)
        dm_gen_and_run:skor-test,go,formula:$(nseq FormulaOrder/ 36 40)
        dm_gen_and_run:skor-test,go,formula:$(nseq FormulaOrder/ 41 45)
        dm_gen_and_run:skor-test,go,formula:FormulaOrder/46
        style_check
      "
      ;;
    'FormulaOrder.java')## TEST
      echo "
        dm_gen_and_run:skor-test,java,formula:$(nseq FormulaOrder/ 1 5)
        dm_gen_and_run:skor-test,java,formula:$(nseq FormulaOrder/ 6 10)
        dm_gen_and_run:skor-test,java,formula:$(nseq FormulaOrder/ 11 15)
        dm_gen_and_run:skor-test,java,formula:$(nseq FormulaOrder/ 16 20)
        dm_gen_and_run:skor-test,java,formula:$(nseq FormulaOrder/ 21 25)
        dm_gen_and_run:skor-test,java,formula:$(nseq FormulaOrder/ 26 30)
        dm_gen_and_run:skor-test,java,formula:$(nseq FormulaOrder/ 31 35)
        dm_gen_and_run:skor-test,java,formula:$(nseq FormulaOrder/ 36 40)
        dm_gen_and_run:skor-test,java,formula:$(nseq FormulaOrder/ 41 45)
        dm_gen_and_run:skor-test,java,formula:FormulaOrder/46
        style_check
      "
      ;;
    'FormulaOrder.cpp') ## TEST
      echo "
        c_safe_apis
        dm_gen_and_run:skor-test,cpp,formula:$(nseq FormulaOrder/ 1 5)
        dm_gen_and_run:skor-test,cpp,formula:$(nseq FormulaOrder/ 6 10)
        dm_gen_and_run:skor-test,cpp,formula:$(nseq FormulaOrder/ 11 15)
        dm_gen_and_run:skor-test,cpp,formula:$(nseq FormulaOrder/ 16 20)
        dm_gen_and_run:skor-test,cpp,formula:$(nseq FormulaOrder/ 21 25)
        dm_gen_and_run:skor-test,cpp,formula:$(nseq FormulaOrder/ 26 30)
        dm_gen_and_run:skor-test,cpp,formula:$(nseq FormulaOrder/ 31 35)
        dm_gen_and_run:skor-test,cpp,formula:$(nseq FormulaOrder/ 36 40)
        dm_gen_and_run:skor-test,cpp,formula:$(nseq FormulaOrder/ 41 45)
        dm_gen_and_run:skor-test,cpp,formula:FormulaOrder/46
        style_check
      "
      ;;
    'FormulaOrder.scm') ## TEST
      echo "
        dm_gen_and_run:skor-test,scm,formula:$(nseq FormulaOrder/ 1 5)
        dm_gen_and_run:skor-test,scm,formula:$(nseq FormulaOrder/ 6 10)
        dm_gen_and_run:skor-test,scm,formula:$(nseq FormulaOrder/ 11 15)
        dm_gen_and_run:skor-test,scm,formula:$(nseq FormulaOrder/ 16 20)
        dm_gen_and_run:skor-test,scm,formula:$(nseq FormulaOrder/ 21 25)
        dm_gen_and_run:skor-test,scm,formula:$(nseq FormulaOrder/ 26 30)
        dm_gen_and_run:skor-test,scm,formula:$(nseq FormulaOrder/ 31 35)
        dm_gen_and_run:skor-test,scm,formula:$(nseq FormulaOrder/ 36 40)
        dm_gen_and_run:skor-test,scm,formula:$(nseq FormulaOrder/ 41 45)
        dm_gen_and_run:skor-test,scm,formula:FormulaOrder/46
        style_check
      "
      ;;
    'MapRoute.go')      ## TEST
      echo "
        go_safe_apis:for_run
        dm_gen_and_run:,go:task1,task2,La1,Lb1,La2,Lb2
        dm_gen_and_run:,go:La10,Lb10,La50,Lb50,La100,Lb100
        dm_gen_and_run:,go:z1,z2,z10,z50,z100,z200,z400
        dm_gen_and_run:,go:c1,c2,c10,c50,c100,c200,c400
        dm_gen_and_run:,go:1,2,10,50,100,200,400
        dm_gen_and_run:,go:s20,s20,s20,s50,s100,s200,s400
        dm_gen_and_run:,go:x,x,La,La,Lb,Lb,L,L,z,z,c,c,s,s
        style_check
      "
      ;;
    'MapRoute.java')    ## TEST
      echo "
        dm_gen_and_run:,java:task1,task2,La1,Lb1,La2,Lb2
        dm_gen_and_run:,java:La10,Lb10,La50,Lb50,La100,Lb100
        dm_gen_and_run:,java:z1,z2,z10,z50,z100,z200,z400
        dm_gen_and_run:,java:c1,c2,c10,c50,c100,c200,c400
        dm_gen_and_run:,java:1,2,10,50,100,200,400
        dm_gen_and_run:,java:s20,s20,s20,s50,s100,s200,s400
        dm_gen_and_run:,java:x,x,La,La,Lb,Lb,L,L,z,z,c,c,s,s,
        style_check
      "
      ;;
    'MapRoute.cpp')     ## TEST
      echo "
        c_safe_apis
        dm_gen_and_run:,cpp:task1,task2,La1,Lb1,La2,Lb2
        dm_gen_and_run:,cpp:La10,Lb10,La50,Lb50,La100,Lb100
        dm_gen_and_run:,cpp:z1,z2,z10,z50,z100,z200,z400
        dm_gen_and_run:,cpp:c1,c2,c10,c50,c100,c200,c400
        dm_gen_and_run:,cpp:1,2,10,50,100,200,400
        dm_gen_and_run:,cpp:s20,s20,s20,s50,s100,s200,s400
        dm_gen_and_run:,cpp:x,x,La,La,Lb,Lb,L,L,z,z,c,c,s,s,
        style_check
      "
      ;;
    'MapRoute.scm')     ## TEST
      echo "
        dm_gen_and_run:,scm:task1,task2,La1,Lb1,La2,Lb2
        dm_gen_and_run:,scm:La10,Lb10,La50,Lb50,La100,Lb100
        dm_gen_and_run:,scm:z1,z2,z10,z50,z100,z200,z400
        dm_gen_and_run:,scm:c1,c2,c10,c50,c100,c200,c400
        dm_gen_and_run:,scm:1,2,10,50,100,200,400
        dm_gen_and_run:,scm:s20,s20,s20,s50,s100,s200,s400
        dm_gen_and_run:,scm:x,x,La,La,Lb,Lb,L,L,z,z,c,c,s,s,
        style_check
      "
      ;;
    'Ideal.go')         ## TEST
      echo "
        go_safe_apis:for_run
        dm_gen_and_run:,go:task,10/20,20/20,20/20,20/20,20/20,20/20
        dm_gen_and_run:,go:20/20,50/100,100/200,200/500
        dm_gen_and_run:,go:2000/5000,1000/50000,20000/50000,max/max,x,x
        dm_gen_and_run:,go:x,x,x,x,x,x,x,x,x,x,x,x
        style_check
      "
      ;;
    'Ideal.java')       ## TEST
      echo "
        dm_gen_and_run:,java:task,10/20,20/20,20/20,20/20,20/20,20/20
        dm_gen_and_run:,java:20/20,50/100,100/200,200/500
        dm_gen_and_run:,java:2000/5000,1000/50000,20000/50000,max/max,x,x
        dm_gen_and_run:,java:x,x,x,x,x,x,x,x,x,x,x,x
        style_check
      "
      ;;
    'Ideal.cpp')        ## TEST
      echo "
        c_safe_apis
        dm_gen_and_run:,cpp:task,10/20,20/20,20/20,20/20,20/20,20/20
        dm_gen_and_run:,cpp:20/20,50/100,100/200,200/500
        dm_gen_and_run:,cpp:2000/5000,1000/50000,20000/50000,max/max,x,x
        dm_gen_and_run:,cpp:x,x,x,x,x,x,x,x,x,x,x,x
        style_check
      "
      ;;
    'Ideal.scm')        ## TEST
      echo "
        dm_gen_and_run:,scm:task,10/20,20/20,20/20,20/20,20/20,20/20
        dm_gen_and_run:,scm:20/20,50/100,100/200,200/500
        dm_gen_and_run:,scm:2000/5000,1000/50000,20000/50000,max/max,x,x
        dm_gen_and_run:,scm:x,x,x,x,x,x,x,x,x,x,x,x
        style_check
      "
      ;;
    'maproute.go')      ## TEST
      missnamed_tests_for 'MapRoute.go'
      ;;
    'map_route.go')     ## TEST
      missnamed_tests_for 'MapRoute.go'
      ;;
    '2024-dm/m2-exam.go') ## TEST
      tests_for "2024-dm/m2-exam-$VARIANT.go"
      ;;
    '2024-dm/m2-exam.java') ## TEST
      tests_for "2024-dm/m2-exam-$VARIANT.java"
      ;;
    '2024-dm/m2-exam.cpp') ## TEST
      tests_for "2024-dm/m2-exam-$VARIANT.cpp"
      ;;
    '2024-dm/m2-exam.scm') ## TEST
      tests_for "2024-dm/m2-exam-$VARIANT.scm"
      ;;
    "2024-dm/m2-exam-z0-test.*") ## TEST
      echo "
        unknown_file:return
      "
      ;;
    '2024-dm/m2-exam-z1.go') ## TEST
      echo "
        go_safe_apis:for_run
        dm_gen_and_run:study-plan,go:task
        dm_gen_and_run:study-plan,go:c10/10,c10/10,c10/10,c,c,c,c,c,c
        dm_gen_and_run:study-plan,go:d10/10,d10/10,d10/10,d,d,d,d,d,d
        dm_gen_and_run:study-plan,go:a10/10,a10/10,a10/10,a,a,a,a,a,a
        dm_gen_and_run:study-plan,go:10/10,10/10,10/10,x,x,x,x,x,x
      "
      ;;
    '2024-dm/m2-exam-z1.java') ## TEST
      echo Curricula > java_class_name.txt
      echo "
        dm_gen_and_run:study-plan,java:task
        dm_gen_and_run:study-plan,java:c10/10,c10/10,c10/10,c,c,c,c,c,c
        dm_gen_and_run:study-plan,java:d10/10,d10/10,d10/10,d,d,d,d,d,d
        dm_gen_and_run:study-plan,java:a10/10,a10/10,a10/10,a,a,a,a,a,a
        dm_gen_and_run:study-plan,java:10/10,10/10,10/10,x,x,x,x,x,x
      "
      ;;
    '2024-dm/m2-exam-z1.cpp') ## TEST
      echo "
        c_safe_apis
        dm_gen_and_run:study-plan,cpp:task
        dm_gen_and_run:study-plan,cpp:c10/10,c10/10,c10/10,c,c,c,c,c,c
        dm_gen_and_run:study-plan,cpp:d10/10,d10/10,d10/10,d,d,d,d,d,d
        dm_gen_and_run:study-plan,cpp:a10/10,a10/10,a10/10,a,a,a,a,a,a
        dm_gen_and_run:study-plan,cpp:10/10,10/10,10/10,x,x,x,x,x,x
      "
      ;;
    '2024-dm/m2-exam-z1.scm') ## TEST
      echo "
        dm_gen_and_run:study-plan,scm:task
        dm_gen_and_run:study-plan,scm:c10/10,c10/10,c10/10,c,c,c,c,c,c
        dm_gen_and_run:study-plan,scm:d10/10,d10/10,d10/10,d,d,d,d,d,d
        dm_gen_and_run:study-plan,scm:a10/10,a10/10,a10/10,a,a,a,a,a,a
        dm_gen_and_run:study-plan,scm:10/10,10/10,10/10,x,x,x,x,x,x
      "
      ;;
    '2024-dm/m2-exam-z2.go') ## TEST
      echo "
        go_safe_apis:for_run
        dm_gen_and_run:pascal-compiler,go:task
        dm_gen_and_run:pascal-compiler,go:n10/3,n10/5,n10/10,n10/0,n,n,n
        dm_gen_and_run:pascal-compiler,go:n100/3,n10/5,n10/50,n100/0,n,n
        dm_gen_and_run:pascal-compiler,go:c10/3,c10/0,c100/1,c100/0,c,c,c
        dm_gen_and_run:pascal-compiler,go:10/3,10/5,10/10,10/0,x,x,x
        dm_gen_and_run:pascal-compiler,go:100/3,10/5,10/50,100/0,x,x,x,x
      "
      ;;
    '2024-dm/m2-exam-z2.java') ## TEST
      echo PascalCompiler > java_class_name.txt
      echo "
        dm_gen_and_run:pascal-compiler,java:task
        dm_gen_and_run:pascal-compiler,java:n10/3,n10/5,n10/10,n10/0,n,n,n
        dm_gen_and_run:pascal-compiler,java:n100/3,n10/5,n10/50,n100/0,n,n
        dm_gen_and_run:pascal-compiler,java:c10/3,c10/0,c100/1,c100/0,c,c,c
        dm_gen_and_run:pascal-compiler,java:10/3,10/5,10/10,10/0,x,x,x
        dm_gen_and_run:pascal-compiler,java:100/3,10/5,10/50,100/0,x,x,x,x
      "
      ;;
    '2024-dm/m2-exam-z2.cpp') ## TEST
      echo "
        c_safe_apis
        dm_gen_and_run:pascal-compiler,cpp:task
        dm_gen_and_run:pascal-compiler,cpp:n10/3,n10/5,n10/10,n10/0,n,n,n
        dm_gen_and_run:pascal-compiler,cpp:n100/3,n10/5,n10/50,n100/0,n,n
        dm_gen_and_run:pascal-compiler,cpp:c10/3,c10/0,c100/1,c100/0,c,c,c
        dm_gen_and_run:pascal-compiler,cpp:10/3,10/5,10/10,10/0,x,x,x
        dm_gen_and_run:pascal-compiler,cpp:100/3,10/5,10/50,100/0,x,x,x,x
      "
      ;;
    '2024-dm/m2-exam-z2.scm') ## TEST
      echo "
        dm_gen_and_run:pascal-compiler,scm:task
        dm_gen_and_run:pascal-compiler,scm:n10/3,n10/5,n10/10,n10/0,n,n,n
        dm_gen_and_run:pascal-compiler,scm:n100/3,n10/5,n10/50,n100/0,n,n
        dm_gen_and_run:pascal-compiler,scm:c10/3,c10/0,c100/1,c100/0,c,c,c
        dm_gen_and_run:pascal-compiler,scm:10/3,10/5,10/10,10/0,x,x,x
        dm_gen_and_run:pascal-compiler,scm:100/3,10/5,10/50,100/0,x,x,x,x
      "
      ;;
    '2024-dm/m2-exam-z3.go') ## TEST
      echo "
        go_safe_apis:for_run
        dm_gen_and_run:strongly-regular,go:task
        dm_gen_and_run:strongly-regular,go:+1,+1,+1,+1,-1,-1,-1,-1,1,1,1,1
        dm_gen_and_run:strongly-regular,go:+2,+2,+2,+2,-2,-2,-2,-2,2,2,2,2
        dm_gen_and_run:strongly-regular,go:+5,+5,+5,+5,-5,-5,-5,-5,5,5,5,5
        dm_gen_and_run:strongly-regular,go:+9,+9,+9,+9,-9,-9,-9,-9,9,9,9,9
        dm_gen_and_run:strongly-regular,go:+x,+x,+x,+x,-x,-x,-x,-x,x,x,x,x
      "
      ;;
    '2024-dm/m2-exam-z3.java') ## TEST
      echo StronglyRegular > java_class_name.txt
      echo "
        dm_gen_and_run:strongly-regular,java:task
        dm_gen_and_run:strongly-regular,java:+1,+1,+1,+1,-1,-1,-1,-1,1,1,1,1
        dm_gen_and_run:strongly-regular,java:+2,+2,+2,+2,-2,-2,-2,-2,2,2,2,2
        dm_gen_and_run:strongly-regular,java:+5,+5,+5,+5,-5,-5,-5,-5,5,5,5,5
        dm_gen_and_run:strongly-regular,java:+9,+9,+9,+9,-9,-9,-9,-9,9,9,9,9
        dm_gen_and_run:strongly-regular,java:+x,+x,+x,+x,-x,-x,-x,-x,x,x,x,x
      "
      ;;
    '2024-dm/m2-exam-z3.cpp') ## TEST
      echo "
        c_safe_apis
        dm_gen_and_run:strongly-regular,cpp:task
        dm_gen_and_run:strongly-regular,cpp:+1,+1,+1,+1,-1,-1,-1,-1,1,1,1,1
        dm_gen_and_run:strongly-regular,cpp:+2,+2,+2,+2,-2,-2,-2,-2,2,2,2,2
        dm_gen_and_run:strongly-regular,cpp:+5,+5,+5,+5,-5,-5,-5,-5,5,5,5,5
        dm_gen_and_run:strongly-regular,cpp:+9,+9,+9,+9,-9,-9,-9,-9,9,9,9,9
        dm_gen_and_run:strongly-regular,cpp:+x,+x,+x,+x,-x,-x,-x,-x,x,x,x,x
      "
      ;;
    '2024-dm/m2-exam-z3.scm') ## TEST
      echo "
        dm_gen_and_run:strongly-regular,scm:task
        dm_gen_and_run:strongly-regular,scm:+1,+1,+1,+1,-1,-1,-1,-1,1,1,1,1
        dm_gen_and_run:strongly-regular,scm:+2,+2,+2,+2,-2,-2,-2,-2,2,2,2,2
        dm_gen_and_run:strongly-regular,scm:+5,+5,+5,+5,-5,-5,-5,-5,5,5,5,5
        dm_gen_and_run:strongly-regular,scm:+9,+9,+9,+9,-9,-9,-9,-9,9,9,9,9
        dm_gen_and_run:strongly-regular,scm:+x,+x,+x,+x,-x,-x,-x,-x,x,x,x,x
      "
      ;;
    '2024-dm/m2-exam-z4.go') ## TEST
      echo "
        go_safe_apis:for_run
        dm_gen_and_run:gc,go:task
        dm_gen_and_run:gc,go:5,5,5,5,10,10,10,10,20,20,30,30,x,x,x,x,x
        style_check
      "
      ;;
    '2024-dm/m2-exam-z4.java') ## TEST
      echo GCModel > java_class_name.txt
      echo "
        dm_gen_and_run:gc,java:task
        dm_gen_and_run:gc,java:5,5,5,5,10,10,10,10,20,20,30,30,x,x,x,x,x
        style_check
      "
      ;;
    '2024-dm/m2-exam-z4.cpp') ## TEST
      echo "
        c_safe_apis
        dm_gen_and_run:gc,cpp:task
        dm_gen_and_run:gc,cpp:5,5,5,5,10,10,10,10,20,20,30,30,x,x,x,x,x
        style_check
      "
      ;;
    '2024-dm/m2-exam-z4.scm') ## TEST
      echo "
        dm_gen_and_run:gc,scm:task
        dm_gen_and_run:gc,scm:5,5,5,5,10,10,10,10,20,20,30,30,x,x,x,x,x
        style_check
      "
      ;;
    '2024-dm/m2-exam-z5.go') ## TEST
      echo "
        go_safe_apis:for_run
        dm_gen_and_run:friends,go:10/10/1/50,10/20/2/50,40/50/3/50
        dm_gen_and_run:friends,go:100/100/1/50,100/100/2/50,100/100/10/50
        dm_gen_and_run:friends,go:x,x,x,x,x,x,x
        style_check
      "
      ;;
    '2024-dm/m2-exam-z5.java') ## TEST
      echo Friends > java_class_name.txt
      echo "
        dm_gen_and_run:friends,java:10/10/1/50,10/20/2/50,40/50/3/50
        dm_gen_and_run:friends,java:100/100/1/50,100/100/2/50,100/100/10/50
        dm_gen_and_run:friends,java:x,x,x,x,x,x,x
        style_check
      "
      ;;
    '2024-dm/m2-exam-z5.cpp') ## TEST
      echo "
        c_safe_apis
        dm_gen_and_run:friends,cpp:10/10/1/50,10/20/2/50,40/50/3/50
        dm_gen_and_run:friends,cpp:100/100/1/50,100/100/2/50,100/100/10/50
        dm_gen_and_run:friends,cpp:x,x,x,x,x,x,x
        style_check
      "
      ;;
    '2024-dm/m2-exam-z5.scm') ## TEST
      echo "
        dm_gen_and_run:friends,scm:10/10/1/50,10/20/2/50,40/50/3/50
        dm_gen_and_run:friends,scm:100/100/1/50,100/100/2/50,100/100/10/50
        dm_gen_and_run:friends,scm:x,x,x,x,x,x,x
        style_check
      "
      ;;
    '2025/dm/m2-defence.go') ## TEST
      tests_for "2025/dm/m2-defence-$VARIANT.go"
      ;;
    '2025/dm/m2-defence.java') ## TEST
      tests_for "2025/dm/m2-defence-$VARIANT.java"
      ;;
    '2025/dm/m2-defence.cpp') ## TEST
      tests_for "2025/dm/m2-defence-$VARIANT.cpp"
      ;;
    '2025/dm/m2-defence.scm') ## TEST
      tests_for "2025/dm/m2-defence-$VARIANT.scm"
      ;;
    "2025/dm/m2-defence-z0-test.*") ## TEST
      echo "
        unknown_file:return
      "
      ;;
    '2025/dm/m2-defence-z1.go') ## TEST
      echo "
        go_safe_apis:for_run
        dm_gen_and_run:study-plan,go:task
        dm_gen_and_run:study-plan,go:c10/10,c10/10,c10/10,c,c,c,c,c,c
        dm_gen_and_run:study-plan,go:d10/10,d10/10,d10/10,d,d,d,d,d,d
        dm_gen_and_run:study-plan,go:a10/10,a10/10,a10/10,a,a,a,a,a,a
        dm_gen_and_run:study-plan,go:10/10,10/10,10/10,x,x,x,x,x,x
        style_check
      "
      ;;
    '2025/dm/m2-defence-z1.java') ## TEST
      echo Curricula > java_class_name.txt
      echo "
        dm_gen_and_run:study-plan,java:task
        dm_gen_and_run:study-plan,java:c10/10,c10/10,c10/10,c,c,c,c,c,c
        dm_gen_and_run:study-plan,java:d10/10,d10/10,d10/10,d,d,d,d,d,d
        dm_gen_and_run:study-plan,java:a10/10,a10/10,a10/10,a,a,a,a,a,a
        dm_gen_and_run:study-plan,java:10/10,10/10,10/10,x,x,x,x,x,x
        style_check
      "
      ;;
    '2025/dm/m2-defence-z1.cpp') ## TEST
      echo "
        c_safe_apis
        dm_gen_and_run:study-plan,cpp:task
        dm_gen_and_run:study-plan,cpp:c10/10,c10/10,c10/10,c,c,c,c,c,c
        dm_gen_and_run:study-plan,cpp:d10/10,d10/10,d10/10,d,d,d,d,d,d
        dm_gen_and_run:study-plan,cpp:a10/10,a10/10,a10/10,a,a,a,a,a,a
        dm_gen_and_run:study-plan,cpp:10/10,10/10,10/10,x,x,x,x,x,x
        style_check
      "
      ;;
    '2025/dm/m2-defence-z1.scm') ## TEST
      echo "
        dm_gen_and_run:study-plan,scm:task
        dm_gen_and_run:study-plan,scm:c10/10,c10/10,c10/10,c,c,c,c,c,c
        dm_gen_and_run:study-plan,scm:d10/10,d10/10,d10/10,d,d,d,d,d,d
        dm_gen_and_run:study-plan,scm:a10/10,a10/10,a10/10,a,a,a,a,a,a
        dm_gen_and_run:study-plan,scm:10/10,10/10,10/10,x,x,x,x,x,x
        style_check
      "
      ;;
    '2025/dm/m2-defence-z2.go') ## TEST
      echo "
        go_safe_apis:for_run
        dm_gen_and_run:pascal-compiler,go:task
        dm_gen_and_run:pascal-compiler,go:n10/3,n10/5,n10/10,n10/0,n,n,n
        dm_gen_and_run:pascal-compiler,go:n100/3,n10/5,n10/50,n100/0,n,n
        dm_gen_and_run:pascal-compiler,go:c10/3,c10/0,c100/1,c100/0,c,c,c
        dm_gen_and_run:pascal-compiler,go:10/3,10/5,10/10,10/0,x,x,x
        dm_gen_and_run:pascal-compiler,go:100/3,10/5,10/50,100/0,x,x,x,x
      "
      ;;
    '2025/dm/m2-defence-z2.java') ## TEST
      echo PascalCompiler > java_class_name.txt
      echo "
        dm_gen_and_run:pascal-compiler,java:task
        dm_gen_and_run:pascal-compiler,java:n10/3,n10/5,n10/10,n10/0,n,n,n
        dm_gen_and_run:pascal-compiler,java:n100/3,n10/5,n10/50,n100/0,n,n
        dm_gen_and_run:pascal-compiler,java:c10/3,c10/0,c100/1,c100/0,c,c,c
        dm_gen_and_run:pascal-compiler,java:10/3,10/5,10/10,10/0,x,x,x
        dm_gen_and_run:pascal-compiler,java:100/3,10/5,10/50,100/0,x,x,x,x
      "
      ;;
    '2025/dm/m2-defence-z2.cpp') ## TEST
      echo "
        c_safe_apis
        dm_gen_and_run:pascal-compiler,cpp:task
        dm_gen_and_run:pascal-compiler,cpp:n10/3,n10/5,n10/10,n10/0,n,n,n
        dm_gen_and_run:pascal-compiler,cpp:n100/3,n10/5,n10/50,n100/0,n,n
        dm_gen_and_run:pascal-compiler,cpp:c10/3,c10/0,c100/1,c100/0,c,c,c
        dm_gen_and_run:pascal-compiler,cpp:10/3,10/5,10/10,10/0,x,x,x
        dm_gen_and_run:pascal-compiler,cpp:100/3,10/5,10/50,100/0,x,x,x,x
      "
      ;;
    '2025/dm/m2-defence-z2.scm') ## TEST
      echo "
        dm_gen_and_run:pascal-compiler,scm:task
        dm_gen_and_run:pascal-compiler,scm:n10/3,n10/5,n10/10,n10/0,n,n,n
        dm_gen_and_run:pascal-compiler,scm:n100/3,n10/5,n10/50,n100/0,n,n
        dm_gen_and_run:pascal-compiler,scm:c10/3,c10/0,c100/1,c100/0,c,c,c
        dm_gen_and_run:pascal-compiler,scm:10/3,10/5,10/10,10/0,x,x,x
        dm_gen_and_run:pascal-compiler,scm:100/3,10/5,10/50,100/0,x,x,x,x
      "
      ;;
    '2025/dm/m2-defence-z3.go') ## TEST
      echo "
        go_safe_apis:for_run
        dm_gen_and_run:friends,go:10/10/1/50,10/20/2/50,40/50/3/50
        dm_gen_and_run:friends,go:100/100/1/50,100/100/2/50,100/100/10/50
        dm_gen_and_run:friends,go:x,x,x,x,x,x,x
        style_check
      "
      ;;
    '2025/dm/m2-defence-z3.java') ## TEST
      echo Friends > java_class_name.txt
      echo "
        dm_gen_and_run:friends,java:10/10/1/50,10/20/2/50,40/50/3/50
        dm_gen_and_run:friends,java:100/100/1/50,100/100/2/50,100/100/10/50
        dm_gen_and_run:friends,java:x,x,x,x,x,x,x
        style_check
      "
      ;;
    '2025/dm/m2-defence-z3.cpp') ## TEST
      echo "
        c_safe_apis
        dm_gen_and_run:friends,cpp:10/10/1/50,10/20/2/50,40/50/3/50
        dm_gen_and_run:friends,cpp:100/100/1/50,100/100/2/50,100/100/10/50
        dm_gen_and_run:friends,cpp:x,x,x,x,x,x,x
        style_check
      "
      ;;
    '2025/dm/m2-defence-z3.scm') ## TEST
      echo "
        dm_gen_and_run:friends,scm:10/10/1/50,10/20/2/50,40/50/3/50
        dm_gen_and_run:friends,scm:100/100/1/50,100/100/2/50,100/100/10/50
        dm_gen_and_run:friends,scm:x,x,x,x,x,x,x
        style_check
      "
      ;;
    '2025/dm/m2-defence-z4.go') ## TEST
      echo "
        go_safe_apis:for_run
        dm_gen_and_run:gc,go:task
        dm_gen_and_run:gc,go:5,5,5,5,10,10,10,10,20,20,30,30,x,x,x,x,x
        style_check
      "
      ;;
    '2025/dm/m2-defence-z4.java') ## TEST
      echo GCModel > java_class_name.txt
      echo "
        dm_gen_and_run:gc,java:task
        dm_gen_and_run:gc,java:5,5,5,5,10,10,10,10,20,20,30,30,x,x,x,x,x
        style_check
      "
      ;;
    '2025/dm/m2-defence-z4.cpp') ## TEST
      echo "
        c_safe_apis
        dm_gen_and_run:gc,cpp:task
        dm_gen_and_run:gc,cpp:5,5,5,5,10,10,10,10,20,20,30,30,x,x,x,x,x
        style_check
      "
      ;;
    '2025/dm/m2-defence-z4.scm') ## TEST
      echo "
        dm_gen_and_run:gc,scm:task
        dm_gen_and_run:gc,scm:5,5,5,5,10,10,10,10,20,20,30,30,x,x,x,x,x
        style_check
      "
      ;;
    '2025/dm/m2-defence-z5.go') ## TEST
      echo "
        go_safe_apis:for_run
        dm_gen_and_run:strongly-regular,go:task
        dm_gen_and_run:strongly-regular,go:+1,+1,+1,+1,-1,-1,-1,-1,1,1,1,1
        dm_gen_and_run:strongly-regular,go:+2,+2,+2,+2,-2,-2,-2,-2,2,2,2,2
        dm_gen_and_run:strongly-regular,go:+5,+5,+5,+5,-5,-5,-5,-5,5,5,5,5
        dm_gen_and_run:strongly-regular,go:+9,+9,+9,+9,-9,-9,-9,-9,9,9,9,9
        dm_gen_and_run:strongly-regular,go:+x,+x,+x,+x,-x,-x,-x,-x,x,x,x,x
      "
      ;;
    '2025/dm/m2-defence-z5.java') ## TEST
      echo StronglyRegular > java_class_name.txt
      echo "
        dm_gen_and_run:strongly-regular,java:task
        dm_gen_and_run:strongly-regular,java:+1,+1,+1,+1,-1,-1,-1,-1,1,1,1,1
        dm_gen_and_run:strongly-regular,java:+2,+2,+2,+2,-2,-2,-2,-2,2,2,2,2
        dm_gen_and_run:strongly-regular,java:+5,+5,+5,+5,-5,-5,-5,-5,5,5,5,5
        dm_gen_and_run:strongly-regular,java:+9,+9,+9,+9,-9,-9,-9,-9,9,9,9,9
        dm_gen_and_run:strongly-regular,java:+x,+x,+x,+x,-x,-x,-x,-x,x,x,x,x
      "
      ;;
    '2025/dm/m2-defence-z5.cpp') ## TEST
      echo "
        c_safe_apis
        dm_gen_and_run:strongly-regular,cpp:task
        dm_gen_and_run:strongly-regular,cpp:+1,+1,+1,+1,-1,-1,-1,-1,1,1,1,1
        dm_gen_and_run:strongly-regular,cpp:+2,+2,+2,+2,-2,-2,-2,-2,2,2,2,2
        dm_gen_and_run:strongly-regular,cpp:+5,+5,+5,+5,-5,-5,-5,-5,5,5,5,5
        dm_gen_and_run:strongly-regular,cpp:+9,+9,+9,+9,-9,-9,-9,-9,9,9,9,9
        dm_gen_and_run:strongly-regular,cpp:+x,+x,+x,+x,-x,-x,-x,-x,x,x,x,x
      "
      ;;
    '2025/dm/m2-defence-z5.scm') ## TEST
      echo "
        dm_gen_and_run:strongly-regular,scm:task
        dm_gen_and_run:strongly-regular,scm:+1,+1,+1,+1,-1,-1,-1,-1,1,1,1,1
        dm_gen_and_run:strongly-regular,scm:+2,+2,+2,+2,-2,-2,-2,-2,2,2,2,2
        dm_gen_and_run:strongly-regular,scm:+5,+5,+5,+5,-5,-5,-5,-5,5,5,5,5
        dm_gen_and_run:strongly-regular,scm:+9,+9,+9,+9,-9,-9,-9,-9,9,9,9,9
        dm_gen_and_run:strongly-regular,scm:+x,+x,+x,+x,-x,-x,-x,-x,x,x,x,x
      "
      ;;
  esac
}


tests_for_dm_3mod() {
  # Комментарии "## TEST" обязательны, по ним грепаются имена тестов
  case "$1" in
    'Canonic.go')       ## TEST
      echo "
        go_safe_apis:for_run
        dm_gen_and_run:,go:task
        dm_gen_and_run:,go:7/3/10,10/25/25,100/25/25,1e3/25/25
        dm_gen_and_run:,go:1e4/25/25,3e4/25/25,7e4/25/25
        dm_gen_and_run:,go:1e5/2/2,100/50/50,x,x,x,x
        style_check
      "
      ;;
    'Canonic.java')     ## TEST
      echo "
        dm_gen_and_run:,java:task
        dm_gen_and_run:,java:7/3/10,10/25/25,100/25/25,1e3/25/25
        dm_gen_and_run:,java:1e4/25/25,3e4/25/25,7e4/25/25
        dm_gen_and_run:,java:1e5/2/2,100/50/50,x,x,x,x
        style_check
      "
      ;;
    'Canonic.cpp')      ## TEST
      echo "
        c_safe_apis
        dm_gen_and_run:,cpp:task
        dm_gen_and_run:,cpp:7/3/10,10/25/25,100/25/25,1e3/25/25
        dm_gen_and_run:,cpp:1e4/25/25,3e4/25/25,7e4/25/25
        dm_gen_and_run:,cpp:1e5/2/2,100/50/50,x,x,x,x
        style_check
      "
      ;;
    'Canonic.scm')      ## TEST
      echo "
        dm_gen_and_run:,scm:task
        dm_gen_and_run:,scm:7/3/10,10/25/25,100/25/25,1e3/25/25
        dm_gen_and_run:,scm:1e4/25/25,3e4/25/25,7e4/25/25
        dm_gen_and_run:,scm:1e5/2/2,100/50/50,x,x,x,x
        style_check
      "
      ;;
    'canonic.go')       ## TEST
      missnamed_tests_for 'Canonic.go'
      ;;
    'Canonic-1.go')     ## TEST
      missnamed_tests_for 'Canonic.go'
      ;;
    'VisMealy.go')      ## TEST
      echo "
        go_safe_apis:for_run
        dm_gen_and_run:,go,graph:task
        dm_gen_and_run:,go,graph:7/3/10,10/20/25,100/25/25,1e3/25/25
        dm_gen_and_run:,go,graph:10/26/50,1e4/26/25,x,x,x,x
        style_check
      "
      ;;
    'VisMealy.java')    ## TEST
      echo "
        dm_gen_and_run:,java,graph:task
        dm_gen_and_run:,java,graph:7/3/10,10/20/25,100/25/25,1e3/25/25
        dm_gen_and_run:,java,graph:10/26/50,1e4/26/25,x,x,x,x
        style_check
      "
      ;;
    'VisMealy.cpp')     ## TEST
      echo "
        c_safe_apis
        dm_gen_and_run:,cpp,graph:task
        dm_gen_and_run:,cpp,graph:7/3/10,10/20/25,100/25/25,1e3/25/25
        dm_gen_and_run:,cpp,graph:10/26/50,1e4/26/25,x,x,x,x
        style_check
      "
      ;;
    'VisMealy.scm')     ## TEST
      echo "
        dm_gen_and_run:,scm,graph:task
        dm_gen_and_run:,scm,graph:7/3/10,10/20/25,100/25/25,1e3/25/25
        dm_gen_and_run:,scm,graph:10/26/50,1e4/26/25,x,x,x,x
        style_check
      "
      ;;
    'LangMealy.go')     ## TEST
      echo "
        go_safe_apis:for_run
        dm_gen_and_run:,go,set:task,task2
        dm_gen_and_run:,go,set:5/5,10/10,20/15,50/15,x,x,x,x,x
        dm_gen_and_run:,go,set:5/5,10/10,20/15,50/15,x,x,x,x,x
        style_check
      "
      ;;
    'LangMealy.java')   ## TEST
      echo "
        dm_gen_and_run:,java,set:task,task2
        dm_gen_and_run:,java,set:5/5,10/10,20/15,50/15,x,x,x,x,x
        dm_gen_and_run:,java,set:5/5,10/10,20/15,50/15,x,x,x,x,x
        style_check
      "
      ;;
    'LangMealy.cpp')    ## TEST
      echo "
        c_safe_apis
        dm_gen_and_run:,cpp,set:task,task2
        dm_gen_and_run:,cpp,set:5/5,10/10,20/15,50/15,x,x,x,x,x
        dm_gen_and_run:,cpp,set:5/5,10/10,20/15,50/15,x,x,x,x,x
        style_check
      "
      ;;
    'LangMealy.scm')    ## TEST
      echo "
        dm_gen_and_run:,scm,set:task,task2
        dm_gen_and_run:,scm,set:5/5,10/10,20/15,50/15,x,x,x,x,x
        dm_gen_and_run:,scm,set:5/5,10/10,20/15,50/15,x,x,x,x,x
        style_check
      "
      ;;
    'MinMealy.go')      ## TEST
      echo "
        go_safe_apis:for_run
        dm_gen_and_run:,go,graph:task
        dm_gen_and_run:,go,graph:7/3/10,10/20/25,100/25/25,1e3/25/25
        dm_gen_and_run:,go,graph:10/26/50,3e3/26/25,x,x,x,x,x
        style_check
      "
      ;;
    'MinMealy.java')    ## TEST
      echo "
        dm_gen_and_run:,java,graph:task
        dm_gen_and_run:,java,graph:7/3/10,10/20/25,100/25/25,1e3/25/25
        dm_gen_and_run:,java,graph:10/26/50,3e3/26/25,x,x,x,x,x
        style_check
      "
      ;;
    'MinMealy.cpp')     ## TEST
      echo "
        c_safe_apis
        dm_gen_and_run:,cpp,graph:task
        dm_gen_and_run:,cpp,graph:7/3/10,10/20/25,100/25/25,1e3/25/25
        dm_gen_and_run:,cpp,graph:10/26/50,3e3/26/25,x,x,x,x,x
        style_check
      "
      ;;
    'MinMealy.scm')     ## TEST
      echo "
        c_safe_apis
        dm_gen_and_run:,scm,graph:task
        dm_gen_and_run:,scm,graph:7/3/10,10/20/25,100/25/25,1e3/25/25
        dm_gen_and_run:,scm,graph:10/26/50,3e3/26/25,x,x,x,x,x
        style_check
      "
      ;;
    'EqMealy.go')       ## TEST
      echo "
        go_safe_apis:for_run
        dm_gen_and_run:,go:+7/3/10,+10/20/25,+100/25/25,+1e3/25/25
        dm_gen_and_run:,go:-7/3/10,-10/20/25,-100/25/25,-1e3/25/25
        dm_gen_and_run:,go:@7/3/10,@10/20/25,@100/25/25,@1e3/25/25
        dm_gen_and_run:,go:7/3/10,10/20/25,100/25/25,1e3/25/25
        dm_gen_and_run:,go:-3e3/50/50,+3e3/50/50,@3e3/50/50,3e3/50/50
        dm_gen_and_run:,go:+,+,+,+,+,+,-,-,-,@,@,@,x,x,x
        style_check
      "
      ;;
    'EqMealy.java')     ## TEST
      echo "
        dm_gen_and_run:,java:+7/3/10,+10/20/25,+100/25/25,+1e3/25/25
        dm_gen_and_run:,java:-7/3/10,-10/20/25,-100/25/25,-1e3/25/25
        dm_gen_and_run:,java:@7/3/10,@10/20/25,@100/25/25,@1e3/25/25
        dm_gen_and_run:,java:7/3/10,10/20/25,100/25/25,1e3/25/25
        dm_gen_and_run:,java:-3e3/50/50,+3e3/50/50,@3e3/50/50,3e3/50/50
        dm_gen_and_run:,java:+,+,+,+,+,+,-,-,-,@,@,@,x,x,x
        style_check
      "
      ;;
    'EqMealy.cpp')      ## TEST
      echo "
        c_safe_apis
        dm_gen_and_run:,cpp:+7/3/10,+10/20/25,+100/25/25,+1e3/25/25
        dm_gen_and_run:,cpp:-7/3/10,-10/20/25,-100/25/25,-1e3/25/25
        dm_gen_and_run:,cpp:@7/3/10,@10/20/25,@100/25/25,@1e3/25/25
        dm_gen_and_run:,cpp:7/3/10,10/20/25,100/25/25,1e3/25/25
        dm_gen_and_run:,cpp:-3e3/50/50,+3e3/50/50,@3e3/50/50,3e3/50/50
        dm_gen_and_run:,cpp:+,+,+,+,+,+,-,-,-,@,@,@,x,x,x
        style_check
      "
      ;;
    'EqMealy.scm')      ## TEST
      echo "
        dm_gen_and_run:,scm:+7/3/10,+10/20/25,+100/25/25,+1e3/25/25
        dm_gen_and_run:,scm:-7/3/10,-10/20/25,-100/25/25,-1e3/25/25
        dm_gen_and_run:,scm:@7/3/10,@10/20/25,@100/25/25,@1e3/25/25
        dm_gen_and_run:,scm:7/3/10,10/20/25,100/25/25,1e3/25/25
        dm_gen_and_run:,scm:-3e3/50/50,+3e3/50/50,@3e3/50/50,3e3/50/50
        dm_gen_and_run:,scm:+,+,+,+,+,+,-,-,-,@,@,@,x,x,x
        style_check
      "
      ;;
    'Mealy2Moore.go')   ## TEST
      echo "
        go_safe_apis:for_run
        dm_gen_and_run:,go,graph:task
        dm_gen_and_run:,go,graph:2/2/2,2/2/2,3/3/3,3/3/3,4/4/4,4/4/4
        dm_gen_and_run:,go,graph:7/7/7,10/10/10,10/10/10,10/10/10
        dm_gen_and_run:,go,graph:2/2/2,50/50/50,90/90/90,x,x,x
      "
      ;;
    'Mealy2Moore.java') ## TEST
      echo "
        dm_gen_and_run:,java,graph:task
        dm_gen_and_run:,java,graph:2/2/2,2/2/2,3/3/3,3/3/3,4/4/4,4/4/4
        dm_gen_and_run:,java,graph:7/7/7,10/10/10,10/10/10,10/10/10
        dm_gen_and_run:,java,graph:2/2/2,50/50/50,90/90/90,x,x,x
      "
      ;;
    'Mealy2Moore.cpp')  ## TEST
      echo "
        c_safe_apis
        dm_gen_and_run:,cpp,graph:task
        dm_gen_and_run:,cpp,graph:2/2/2,2/2/2,3/3/3,3/3/3,4/4/4,4/4/4
        dm_gen_and_run:,cpp,graph:7/7/7,10/10/10,10/10/10,10/10/10
        dm_gen_and_run:,cpp,graph:2/2/2,50/50/50,90/90/90,x,x,x
        style_check
      "
      ;;
    'Mealy2Moore.scm')  ## TEST
      echo "
        c_safe_apis
        dm_gen_and_run:,scm,graph:task
        dm_gen_and_run:,scm,graph:2/2/2,2/2/2,3/3/3,3/3/3,4/4/4,4/4/4
        dm_gen_and_run:,scm,graph:7/7/7,10/10/10,10/10/10,10/10/10
        dm_gen_and_run:,scm,graph:2/2/2,50/50/50,90/90/90,x,x,x
        style_check
      "
      ;;
    'Mealy2Moore..go')  ## TEST
      missnamed_tests_for 'Mealy2Moore.go'
      ;;
    'mealy2moore.go')   ## TEST
      missnamed_tests_for 'Mealy2Moore.go'
      ;;
    'DetRec.go')        ## TEST
      echo "
        go_safe_apis:for_run
        dm_gen_and_run:skor-test,go,graph:$(nseq DetRec/ 1 3)
        dm_gen_and_run:skor-test,go,graph:$(nseq DetRec/ 4 6)
        dm_gen_and_run:skor-test,go,graph:$(nseq DetRec/ 7 9)
        style_check
      "
      ;;
    'DetRec.java')      ## TEST
      echo "
        dm_gen_and_run:skor-test,java,graph:$(nseq DetRec/ 1 3)
        dm_gen_and_run:skor-test,java,graph:$(nseq DetRec/ 4 6)
        dm_gen_and_run:skor-test,java,graph:$(nseq DetRec/ 7 9)
        style_check
      "
      ;;
    'DetRec.cpp')       ## TEST
      echo "
        c_safe_apis
        dm_gen_and_run:skor-test,cpp,graph:$(nseq DetRec/ 1 3)
        dm_gen_and_run:skor-test,cpp,graph:$(nseq DetRec/ 4 6)
        dm_gen_and_run:skor-test,cpp,graph:$(nseq DetRec/ 7 9)
        style_check
      "
      ;;
    'DetRec.scm')       ## TEST
      echo "
        dm_gen_and_run:skor-test,scm,graph:$(nseq DetRec/ 1 3)
        dm_gen_and_run:skor-test,scm,graph:$(nseq DetRec/ 4 6)
        dm_gen_and_run:skor-test,scm,graph:$(nseq DetRec/ 7 9)
        style_check
      "
      ;;
    'detrec.go')        ## TEST
      missnamed_tests_for 'DetRec.go'
      ;;
    'main.cpp')         ## TEST
      echo "
        unknown_file:return
      "
      ;;
    '2024-dm/m3-exam.go') ## TEST
      tests_for "2024-dm/m3-exam-$VARIANT.go"
      ;;
    '2024-dm/m3-exam.java') ## TEST
      tests_for "2024-dm/m3-exam-$VARIANT.java"
      ;;
    '2024-dm/m3-exam.cpp') ## TEST
      tests_for "2024-dm/m3-exam-$VARIANT.cpp"
      ;;
    '2024-dm/m3-exam.scm') ## TEST
      tests_for "2024-dm/m3-exam-$VARIANT.scm"
      ;;
    "2024-dm/m3-exam-z0-test.*") ## TEST
      echo "
        unknown_file:return
      "
      ;;
    '2024-dm/m3-exam-z1.go') ## TEST
      echo "
        go_safe_apis:for_run
        dm_gen_and_run:diff-automata,go:task
        dm_gen_and_run:diff-automata,go:+10/10/2,+10/10/5,+10/10/5,+,+,+,+,+
        dm_gen_and_run:diff-automata,go:-10/10/2,-10/10/5,-10/10/5,-,-,-,-,-
        dm_gen_and_run:diff-automata,go:@10/10/2,@10/10/5,@10/10/5,@,@,@,@,@
        dm_gen_and_run:diff-automata,go:x,x,x,x,x,x,x,x,x,x,x
      "
      ;;
    '2024-dm/m3-exam-z1.java') ## TEST
      echo DiffAutomata > java_class_name.txt
      echo "
        dm_gen_and_run:diff-automata,java:task
        dm_gen_and_run:diff-automata,java:+10/10/2,+10/10/5,+10/10/5,+,+,+,+,+
        dm_gen_and_run:diff-automata,java:-10/10/2,-10/10/5,-10/10/5,-,-,-,-,-
        dm_gen_and_run:diff-automata,java:@10/10/2,@10/10/5,@10/10/5,@,@,@,@,@
        dm_gen_and_run:diff-automata,java:x,x,x,x,x,x,x,x,x,x,x
      "
      ;;
    '2024-dm/m3-exam-z1.cpp') ## TEST
      echo "
        c_safe_apis
        dm_gen_and_run:diff-automata,cpp:task
        dm_gen_and_run:diff-automata,cpp:+10/10/2,+10/10/5,+10/10/5,+,+,+,+,+
        dm_gen_and_run:diff-automata,cpp:-10/10/2,-10/10/5,-10/10/5,-,-,-,-,-
        dm_gen_and_run:diff-automata,cpp:@10/10/2,@10/10/5,@10/10/5,@,@,@,@,@
        dm_gen_and_run:diff-automata,cpp:x,x,x,x,x,x,x,x,x,x,x
      "
      ;;
    '2024-dm/m3-exam-z1.scm') ## TEST
      echo "
        dm_gen_and_run:diff-automata,scm:task
        dm_gen_and_run:diff-automata,scm:+10/10/2,+10/10/5,+10/10/5,+,+,+,+,+
        dm_gen_and_run:diff-automata,scm:-10/10/2,-10/10/5,-10/10/5,-,-,-,-,-
        dm_gen_and_run:diff-automata,scm:@10/10/2,@10/10/5,@10/10/5,@,@,@,@,@
        dm_gen_and_run:diff-automata,scm:x,x,x,x,x,x,x,x,x,x,x
      "
      ;;
    '2024-dm/m3-exam-z2.go') ## TEST
      echo "
        go_safe_apis:for_run
        dm_gen_and_run:long-word,go:task
        dm_gen_and_run:long-word,go:o5/5,o5/5,o10/10,o100/100,o,o,o,o
        dm_gen_and_run:long-word,go:a5/5,a5/5,a10/10,a100/100,a,a,a,a
        dm_gen_and_run:long-word,go:i5/5,i5/5,i10/10,i100/100,i,i,i,i
        dm_gen_and_run:long-word,go:n5/5,n5/5,n10/10,n100/100,n,n,n,n
        dm_gen_and_run:long-word,go:5/5,5/5,10/10,100/100,x,x,x,x
      "
      ;;
    '2024-dm/m3-exam-z2.java') ## TEST
      echo LongWord > java_class_name.txt
      echo "
        dm_gen_and_run:long-word,java:task
        dm_gen_and_run:long-word,java:o5/5,o5/5,o10/10,o100/100,o,o,o,o
        dm_gen_and_run:long-word,java:a5/5,a5/5,a10/10,a100/100,a,a,a,a
        dm_gen_and_run:long-word,java:i5/5,i5/5,i10/10,i100/100,i,i,i,i
        dm_gen_and_run:long-word,java:n5/5,n5/5,n10/10,n100/100,n,n,n,n
        dm_gen_and_run:long-word,java:5/5,5/5,10/10,100/100,x,x,x,x
      "
      ;;
    '2024-dm/m3-exam-z2.cpp') ## TEST
      echo "
        c_safe_apis
        dm_gen_and_run:long-word,cpp:task
        dm_gen_and_run:long-word,cpp:o5/5,o5/5,o10/10,o100/100,o,o,o,o
        dm_gen_and_run:long-word,cpp:a5/5,a5/5,a10/10,a100/100,a,a,a,a
        dm_gen_and_run:long-word,cpp:i5/5,i5/5,i10/10,i100/100,i,i,i,i
        dm_gen_and_run:long-word,cpp:n5/5,n5/5,n10/10,n100/100,n,n,n,n
        dm_gen_and_run:long-word,cpp:5/5,5/5,10/10,100/100,x,x,x,x
      "
      ;;
    '2024-dm/m3-exam-z2.scm') ## TEST
      echo "
        dm_gen_and_run:long-word,scm:task
        dm_gen_and_run:long-word,scm:o5/5,o5/5,o10/10,o100/100,o,o,o,o
        dm_gen_and_run:long-word,scm:a5/5,a5/5,a10/10,a100/100,a,a,a,a
        dm_gen_and_run:long-word,scm:i5/5,i5/5,i10/10,i100/100,i,i,i,i
        dm_gen_and_run:long-word,scm:n5/5,n5/5,n10/10,n100/100,n,n,n,n
        dm_gen_and_run:long-word,scm:5/5,5/5,10/10,100/100,x,x,x,x
      "
      ;;
    '2024-dm/m3-exam-z3.go') ## TEST
      echo "
        go_safe_apis:for_run
        dm_gen_and_run:mealy-dfa,go:task
        dm_gen_and_run:mealy-dfa,go:1/1/1/1,2/2/2/2,3/3/3/3
        dm_gen_and_run:mealy-dfa,go:3/3/3/3=@,3/3/3/3=1,3/3/3/3=2
        dm_gen_and_run:mealy-dfa,go:4/4/4/4=@,4/4/4/4=1,4/4/4/4=2
        dm_gen_and_run:mealy-dfa,go:5/5/5/5=1,5/5/5/5=2,5/5/5/5=3
        dm_gen_and_run:mealy-dfa,go:6/6/6/6=1,6/6/6/6=2,6/6/6/6=3
        dm_gen_and_run:mealy-dfa,go:7/7/7/7=1,7/7/7/7=2,7/7/7/7=2
        dm_gen_and_run:mealy-dfa,go:x,x,x,x,x,x,x
      "
      ;;
    '2024-dm/m3-exam-z3.java') ## TEST
      echo MealyDFA > java_class_name.txt
      echo "
        dm_gen_and_run:mealy-dfa,java:task
        dm_gen_and_run:mealy-dfa,java:1/1/1/1,2/2/2/2,3/3/3/3
        dm_gen_and_run:mealy-dfa,java:3/3/3/3=@,3/3/3/3=1,3/3/3/3=2
        dm_gen_and_run:mealy-dfa,java:4/4/4/4=@,4/4/4/4=1,4/4/4/4=2
        dm_gen_and_run:mealy-dfa,java:5/5/5/5=1,5/5/5/5=2,5/5/5/5=3
        dm_gen_and_run:mealy-dfa,java:6/6/6/6=1,6/6/6/6=2,6/6/6/6=3
        dm_gen_and_run:mealy-dfa,java:7/7/7/7=1,7/7/7/7=2,7/7/7/7=2
        dm_gen_and_run:mealy-dfa,java:x,x,x,x,x,x,x
      "
      ;;
    '2024-dm/m3-exam-z3.cpp') ## TEST
      echo "
        c_safe_apis
        dm_gen_and_run:mealy-dfa,cpp:task
        dm_gen_and_run:mealy-dfa,cpp:1/1/1/1,2/2/2/2,3/3/3/3
        dm_gen_and_run:mealy-dfa,cpp:3/3/3/3=@,3/3/3/3=1,3/3/3/3=2
        dm_gen_and_run:mealy-dfa,cpp:4/4/4/4=@,4/4/4/4=1,4/4/4/4=2
        dm_gen_and_run:mealy-dfa,cpp:5/5/5/5=1,5/5/5/5=2,5/5/5/5=3
        dm_gen_and_run:mealy-dfa,cpp:6/6/6/6=1,6/6/6/6=2,6/6/6/6=3
        dm_gen_and_run:mealy-dfa,cpp:7/7/7/7=1,7/7/7/7=2,7/7/7/7=2
        dm_gen_and_run:mealy-dfa,cpp:x,x,x,x,x,x,x
      "
      ;;
    '2024-dm/m3-exam-z3.scm') ## TEST
      echo "
        dm_gen_and_run:mealy-dfa,scm:task
        dm_gen_and_run:mealy-dfa,scm:1/1/1/1,2/2/2/2,3/3/3/3
        dm_gen_and_run:mealy-dfa,scm:3/3/3/3=@,3/3/3/3=1,3/3/3/3=2
        dm_gen_and_run:mealy-dfa,scm:4/4/4/4=@,4/4/4/4=1,4/4/4/4=2
        dm_gen_and_run:mealy-dfa,scm:5/5/5/5=1,5/5/5/5=2,5/5/5/5=3
        dm_gen_and_run:mealy-dfa,scm:6/6/6/6=1,6/6/6/6=2,6/6/6/6=3
        dm_gen_and_run:mealy-dfa,scm:7/7/7/7=1,7/7/7/7=2,7/7/7/7=2
        dm_gen_and_run:mealy-dfa,scm:x,x,x,x,x,x,x
      "
      ;;
    '2024-dm/m3-exam-z4.go') ## TEST
      echo "
        go_safe_apis:for_run
        dm_gen_and_run:mealy-mealy,go:1/1/1/1,2/2/2/2,3/3/3/3,4/4/4/4
        dm_gen_and_run:mealy-mealy,go:5/5/5/5,5/5/5/5,6/6/6/6,7/7/7/7
        dm_gen_and_run:mealy-mealy,go:5/4/6/3,3/5/2/4,5/6/4/3,3/5/4/6
        dm_gen_and_run:mealy-mealy,go:5/2/5/3,5/2/5/3,5/2/5/3,5/2/5/3,
        dm_gen_and_run:mealy-mealy,go:x,x,x,x,x,x,x
        style_check
      "
      ;;
    '2024-dm/m3-exam-z4.java') ## TEST
      echo MealyMealy > java_class_name.txt
      echo "
        dm_gen_and_run:mealy-mealy,java:1/1/1/1,2/2/2/2,3/3/3/3,4/4/4/4
        dm_gen_and_run:mealy-mealy,java:5/5/5/5,5/5/5/5,6/6/6/6,7/7/7/7
        dm_gen_and_run:mealy-mealy,java:5/4/6/3,3/5/2/4,5/6/4/3,3/5/4/6
        dm_gen_and_run:mealy-mealy,java:5/2/5/3,5/2/5/3,5/2/5/3,5/2/5/3,
        dm_gen_and_run:mealy-mealy,java:x,x,x,x,x,x,x
        style_check
      "
      ;;
    '2024-dm/m3-exam-z4.cpp') ## TEST
      echo "
        c_safe_apis
        dm_gen_and_run:mealy-mealy,cpp:1/1/1/1,2/2/2/2,3/3/3/3,4/4/4/4
        dm_gen_and_run:mealy-mealy,cpp:5/5/5/5,5/5/5/5,6/6/6/6,7/7/7/7
        dm_gen_and_run:mealy-mealy,cpp:5/4/6/3,3/5/2/4,5/6/4/3,3/5/4/6
        dm_gen_and_run:mealy-mealy,cpp:5/2/5/3,5/2/5/3,5/2/5/3,5/2/5/3,
        dm_gen_and_run:mealy-mealy,cpp:x,x,x,x,x,x,x
        style_check
      "
      ;;
    '2024-dm/m3-exam-z4.scm') ## TEST
      echo "
        dm_gen_and_run:mealy-mealy,scm:1/1/1/1,2/2/2/2,3/3/3/3,4/4/4/4
        dm_gen_and_run:mealy-mealy,scm:5/5/5/5,5/5/5/5,6/6/6/6,7/7/7/7
        dm_gen_and_run:mealy-mealy,scm:5/4/6/3,3/5/2/4,5/6/4/3,3/5/4/6
        dm_gen_and_run:mealy-mealy,scm:5/2/5/3,5/2/5/3,5/2/5/3,5/2/5/3,
        dm_gen_and_run:mealy-mealy,scm:x,x,x,x,x,x,x
        style_check
      "
      ;;
    '2024-dm/m3-exam-z5.go') ## TEST
      echo "
        go_safe_apis:for_run
        dm_gen_and_run:moore-moore,go:1/1/1/1,2/2/2/2,3/3/3/3,4/4/4/4
        dm_gen_and_run:moore-moore,go:5/5/5/5,5/5/5/5,6/6/6/6,7/7/7/7
        dm_gen_and_run:moore-moore,go:5/4/6/3,3/5/2/4,5/6/4/3,3/5/4/6
        dm_gen_and_run:moore-moore,go:5/2/5/3,5/2/5/3,5/2/5/3,5/2/5/3,
        dm_gen_and_run:moore-moore,go:x,x,x,x,x,x,x
        style_check
      "
      ;;
    '2024-dm/m3-exam-z5.java') ## TEST
      echo MooreMoore > java_class_name.txt
      echo "
        dm_gen_and_run:moore-moore,java:1/1/1/1,2/2/2/2,3/3/3/3,4/4/4/4
        dm_gen_and_run:moore-moore,java:5/5/5/5,5/5/5/5,6/6/6/6,7/7/7/7
        dm_gen_and_run:moore-moore,java:5/4/6/3,3/5/2/4,5/6/4/3,3/5/4/6
        dm_gen_and_run:moore-moore,java:5/2/5/3,5/2/5/3,5/2/5/3,5/2/5/3,
        dm_gen_and_run:moore-moore,java:x,x,x,x,x,x,x
        style_check
      "
      ;;
    '2024-dm/m3-exam-z5.cpp') ## TEST
      echo "
        c_safe_apis
        dm_gen_and_run:moore-moore,cpp:1/1/1/1,2/2/2/2,3/3/3/3,4/4/4/4
        dm_gen_and_run:moore-moore,cpp:5/5/5/5,5/5/5/5,6/6/6/6,7/7/7/7
        dm_gen_and_run:moore-moore,cpp:5/4/6/3,3/5/2/4,5/6/4/3,3/5/4/6
        dm_gen_and_run:moore-moore,cpp:5/2/5/3,5/2/5/3,5/2/5/3,5/2/5/3,
        dm_gen_and_run:moore-moore,cpp:x,x,x,x,x,x,x
        style_check
      "
      ;;
    '2024-dm/m3-exam-z5.scm') ## TEST
      echo "
        dm_gen_and_run:moore-moore,scm:1/1/1/1,2/2/2/2,3/3/3/3,4/4/4/4
        dm_gen_and_run:moore-moore,scm:5/5/5/5,5/5/5/5,6/6/6/6,7/7/7/7
        dm_gen_and_run:moore-moore,scm:5/4/6/3,3/5/2/4,5/6/4/3,3/5/4/6
        dm_gen_and_run:moore-moore,scm:5/2/5/3,5/2/5/3,5/2/5/3,5/2/5/3,
        dm_gen_and_run:moore-moore,scm:x,x,x,x,x,x,x
        style_check
      "
      ;;
    '2025/dm/m3-defence.go') ## TEST
      tests_for "2025/dm/m3-defence-$VARIANT.go"
      ;;
    '2025/dm/m3-defence.java') ## TEST
      tests_for "2025/dm/m3-defence-$VARIANT.java"
      ;;
    '2025/dm/m3-defence.cpp') ## TEST
      tests_for "2025/dm/m3-defence-$VARIANT.cpp"
      ;;
    '2025/dm/m3-defence.scm') ## TEST
      tests_for "2025/dm/m3-defence-$VARIANT.scm"
      ;;
    "2025/dm/m3-defence-z0-test.*") ## TEST
      echo "
        unknown_file:return
      "
      ;;
    '2025/dm/m3-defence-z1.go') ## TEST
      echo "
        go_safe_apis:for_run
        dm_gen_and_run:diff-automata,go:task
        dm_gen_and_run:diff-automata,go:+10/10/2,+10/10/5,+10/10/5,+,+,+,+,+
        dm_gen_and_run:diff-automata,go:-10/10/2,-10/10/5,-10/10/5,-,-,-,-,-
        dm_gen_and_run:diff-automata,go:@10/10/2,@10/10/5,@10/10/5,@,@,@,@,@
        dm_gen_and_run:diff-automata,go:x,x,x,x,x,x,x,x,x,x,x
        style_check
      "
      ;;
    '2025/dm/m3-defence-z1.java') ## TEST
      echo DiffAutomata > java_class_name.txt
      echo "
        dm_gen_and_run:diff-automata,java:task
        dm_gen_and_run:diff-automata,java:+10/10/2,+10/10/5,+10/10/5,+,+,+,+,+
        dm_gen_and_run:diff-automata,java:-10/10/2,-10/10/5,-10/10/5,-,-,-,-,-
        dm_gen_and_run:diff-automata,java:@10/10/2,@10/10/5,@10/10/5,@,@,@,@,@
        dm_gen_and_run:diff-automata,java:x,x,x,x,x,x,x,x,x,x,x
        style_check
      "
      ;;
    '2025/dm/m3-defence-z1.cpp') ## TEST
      echo "
        c_safe_apis
        dm_gen_and_run:diff-automata,cpp:task
        dm_gen_and_run:diff-automata,cpp:+10/10/2,+10/10/5,+10/10/5,+,+,+,+,+
        dm_gen_and_run:diff-automata,cpp:-10/10/2,-10/10/5,-10/10/5,-,-,-,-,-
        dm_gen_and_run:diff-automata,cpp:@10/10/2,@10/10/5,@10/10/5,@,@,@,@,@
        dm_gen_and_run:diff-automata,cpp:x,x,x,x,x,x,x,x,x,x,x
        style_check
      "
      ;;
    '2025/dm/m3-defence-z1.scm') ## TEST
      echo "
        dm_gen_and_run:diff-automata,scm:task
        dm_gen_and_run:diff-automata,scm:+10/10/2,+10/10/5,+10/10/5,+,+,+,+,+
        dm_gen_and_run:diff-automata,scm:-10/10/2,-10/10/5,-10/10/5,-,-,-,-,-
        dm_gen_and_run:diff-automata,scm:@10/10/2,@10/10/5,@10/10/5,@,@,@,@,@
        dm_gen_and_run:diff-automata,scm:x,x,x,x,x,x,x,x,x,x,x
        style_check
      "
      ;;
    '2025/dm/m3-defence-z2.go') ## TEST
      echo "
        go_safe_apis:for_run
        dm_gen_and_run:long-word,go:task
        dm_gen_and_run:long-word,go:o5/5,o5/5,o10/10,o100/100,o,o,o,o
        dm_gen_and_run:long-word,go:a5/5,a5/5,a10/10,a100/100,a,a,a,a
        dm_gen_and_run:long-word,go:i5/5,i5/5,i10/10,i100/100,i,i,i,i
        dm_gen_and_run:long-word,go:n5/5,n5/5,n10/10,n100/100,n,n,n,n
        dm_gen_and_run:long-word,go:5/5,5/5,10/10,100/100,x,x,x,x
      "
      ;;
    '2025/dm/m3-defence-z2.java') ## TEST
      echo LongWord > java_class_name.txt
      echo "
        dm_gen_and_run:long-word,java:task
        dm_gen_and_run:long-word,java:o5/5,o5/5,o10/10,o100/100,o,o,o,o
        dm_gen_and_run:long-word,java:a5/5,a5/5,a10/10,a100/100,a,a,a,a
        dm_gen_and_run:long-word,java:i5/5,i5/5,i10/10,i100/100,i,i,i,i
        dm_gen_and_run:long-word,java:n5/5,n5/5,n10/10,n100/100,n,n,n,n
        dm_gen_and_run:long-word,java:5/5,5/5,10/10,100/100,x,x,x,x
      "
      ;;
    '2025/dm/m3-defence-z2.cpp') ## TEST
      echo "
        c_safe_apis
        dm_gen_and_run:long-word,cpp:task
        dm_gen_and_run:long-word,cpp:o5/5,o5/5,o10/10,o100/100,o,o,o,o
        dm_gen_and_run:long-word,cpp:a5/5,a5/5,a10/10,a100/100,a,a,a,a
        dm_gen_and_run:long-word,cpp:i5/5,i5/5,i10/10,i100/100,i,i,i,i
        dm_gen_and_run:long-word,cpp:n5/5,n5/5,n10/10,n100/100,n,n,n,n
        dm_gen_and_run:long-word,cpp:5/5,5/5,10/10,100/100,x,x,x,x
      "
      ;;
    '2025/dm/m3-defence-z2.scm') ## TEST
      echo "
        dm_gen_and_run:long-word,scm:task
        dm_gen_and_run:long-word,scm:o5/5,o5/5,o10/10,o100/100,o,o,o,o
        dm_gen_and_run:long-word,scm:a5/5,a5/5,a10/10,a100/100,a,a,a,a
        dm_gen_and_run:long-word,scm:i5/5,i5/5,i10/10,i100/100,i,i,i,i
        dm_gen_and_run:long-word,scm:n5/5,n5/5,n10/10,n100/100,n,n,n,n
        dm_gen_and_run:long-word,scm:5/5,5/5,10/10,100/100,x,x,x,x
      "
      ;;
    '2025/dm/m3-defence-z3.go') ## TEST
      echo "
        go_safe_apis:for_run
        dm_gen_and_run:mealy-dfa,go:task
        dm_gen_and_run:mealy-dfa,go:1/1/1/1,2/2/2/2,3/3/3/3
        dm_gen_and_run:mealy-dfa,go:3/3/3/3=@,3/3/3/3=1,3/3/3/3=2
        dm_gen_and_run:mealy-dfa,go:4/4/4/4=@,4/4/4/4=1,4/4/4/4=2
        dm_gen_and_run:mealy-dfa,go:5/5/5/5=1,5/5/5/5=2,5/5/5/5=3
        dm_gen_and_run:mealy-dfa,go:6/6/6/6=1,6/6/6/6=2,6/6/6/6=3
        dm_gen_and_run:mealy-dfa,go:7/7/7/7=1,7/7/7/7=2,7/7/7/7=2
        dm_gen_and_run:mealy-dfa,go:x,x,x,x,x,x,x
      "
      ;;
    '2025/dm/m3-defence-z3.java') ## TEST
      echo MealyDFA > java_class_name.txt
      echo "
        dm_gen_and_run:mealy-dfa,java:task
        dm_gen_and_run:mealy-dfa,java:1/1/1/1,2/2/2/2,3/3/3/3
        dm_gen_and_run:mealy-dfa,java:3/3/3/3=@,3/3/3/3=1,3/3/3/3=2
        dm_gen_and_run:mealy-dfa,java:4/4/4/4=@,4/4/4/4=1,4/4/4/4=2
        dm_gen_and_run:mealy-dfa,java:5/5/5/5=1,5/5/5/5=2,5/5/5/5=3
        dm_gen_and_run:mealy-dfa,java:6/6/6/6=1,6/6/6/6=2,6/6/6/6=3
        dm_gen_and_run:mealy-dfa,java:7/7/7/7=1,7/7/7/7=2,7/7/7/7=2
        dm_gen_and_run:mealy-dfa,java:x,x,x,x,x,x,x
      "
      ;;
    '2025/dm/m3-defence-z3.cpp') ## TEST
      echo "
        c_safe_apis
        dm_gen_and_run:mealy-dfa,cpp:task
        dm_gen_and_run:mealy-dfa,cpp:1/1/1/1,2/2/2/2,3/3/3/3
        dm_gen_and_run:mealy-dfa,cpp:3/3/3/3=@,3/3/3/3=1,3/3/3/3=2
        dm_gen_and_run:mealy-dfa,cpp:4/4/4/4=@,4/4/4/4=1,4/4/4/4=2
        dm_gen_and_run:mealy-dfa,cpp:5/5/5/5=1,5/5/5/5=2,5/5/5/5=3
        dm_gen_and_run:mealy-dfa,cpp:6/6/6/6=1,6/6/6/6=2,6/6/6/6=3
        dm_gen_and_run:mealy-dfa,cpp:7/7/7/7=1,7/7/7/7=2,7/7/7/7=2
        dm_gen_and_run:mealy-dfa,cpp:x,x,x,x,x,x,x
      "
      ;;
    '2025/dm/m3-defence-z3.scm') ## TEST
      echo "
        dm_gen_and_run:mealy-dfa,scm:task
        dm_gen_and_run:mealy-dfa,scm:1/1/1/1,2/2/2/2,3/3/3/3
        dm_gen_and_run:mealy-dfa,scm:3/3/3/3=@,3/3/3/3=1,3/3/3/3=2
        dm_gen_and_run:mealy-dfa,scm:4/4/4/4=@,4/4/4/4=1,4/4/4/4=2
        dm_gen_and_run:mealy-dfa,scm:5/5/5/5=1,5/5/5/5=2,5/5/5/5=3
        dm_gen_and_run:mealy-dfa,scm:6/6/6/6=1,6/6/6/6=2,6/6/6/6=3
        dm_gen_and_run:mealy-dfa,scm:7/7/7/7=1,7/7/7/7=2,7/7/7/7=2
        dm_gen_and_run:mealy-dfa,scm:x,x,x,x,x,x,x
      "
      ;;
    '2025/dm/m3-defence-z4.go') ## TEST
      echo "
        go_safe_apis:for_run
        dm_gen_and_run:mealy-mealy,go:1/1/1/1,2/2/2/2,3/3/3/3,4/4/4/4
        dm_gen_and_run:mealy-mealy,go:5/5/5/5,5/5/5/5,6/6/6/6,7/7/7/7
        dm_gen_and_run:mealy-mealy,go:5/4/6/3,3/5/2/4,5/6/4/3,3/5/4/6
        dm_gen_and_run:mealy-mealy,go:5/2/5/3,5/2/5/3,5/2/5/3,5/2/5/3,
        dm_gen_and_run:mealy-mealy,go:x,x,x,x,x,x,x
        style_check
      "
      ;;
    '2025/dm/m3-defence-z4.java') ## TEST
      echo MealyMealy > java_class_name.txt
      echo "
        dm_gen_and_run:mealy-mealy,java:1/1/1/1,2/2/2/2,3/3/3/3,4/4/4/4
        dm_gen_and_run:mealy-mealy,java:5/5/5/5,5/5/5/5,6/6/6/6,7/7/7/7
        dm_gen_and_run:mealy-mealy,java:5/4/6/3,3/5/2/4,5/6/4/3,3/5/4/6
        dm_gen_and_run:mealy-mealy,java:5/2/5/3,5/2/5/3,5/2/5/3,5/2/5/3,
        dm_gen_and_run:mealy-mealy,java:x,x,x,x,x,x,x
        style_check
      "
      ;;
    '2025/dm/m3-defence-z4.cpp') ## TEST
      echo "
        c_safe_apis
        dm_gen_and_run:mealy-mealy,cpp:1/1/1/1,2/2/2/2,3/3/3/3,4/4/4/4
        dm_gen_and_run:mealy-mealy,cpp:5/5/5/5,5/5/5/5,6/6/6/6,7/7/7/7
        dm_gen_and_run:mealy-mealy,cpp:5/4/6/3,3/5/2/4,5/6/4/3,3/5/4/6
        dm_gen_and_run:mealy-mealy,cpp:5/2/5/3,5/2/5/3,5/2/5/3,5/2/5/3,
        dm_gen_and_run:mealy-mealy,cpp:x,x,x,x,x,x,x
        style_check
      "
      ;;
    '2025/dm/m3-defence-z4.scm') ## TEST
      echo "
        dm_gen_and_run:mealy-mealy,scm:1/1/1/1,2/2/2/2,3/3/3/3,4/4/4/4
        dm_gen_and_run:mealy-mealy,scm:5/5/5/5,5/5/5/5,6/6/6/6,7/7/7/7
        dm_gen_and_run:mealy-mealy,scm:5/4/6/3,3/5/2/4,5/6/4/3,3/5/4/6
        dm_gen_and_run:mealy-mealy,scm:5/2/5/3,5/2/5/3,5/2/5/3,5/2/5/3,
        dm_gen_and_run:mealy-mealy,scm:x,x,x,x,x,x,x
        style_check
      "
      ;;
    '2025/dm/m3-defence-z5.go') ## TEST
      echo "
        go_safe_apis:for_run
        dm_gen_and_run:moore-moore,go:1/1/1/1,2/2/2/2,3/3/3/3,4/4/4/4
        dm_gen_and_run:moore-moore,go:5/5/5/5,5/5/5/5,6/6/6/6,7/7/7/7
        dm_gen_and_run:moore-moore,go:5/4/6/3,3/5/2/4,5/6/4/3,3/5/4/6
        dm_gen_and_run:moore-moore,go:5/2/5/3,5/2/5/3,5/2/5/3,5/2/5/3,
        dm_gen_and_run:moore-moore,go:x,x,x,x,x,x,x
        style_check
      "
      ;;
    '2025/dm/m3-defence-z5.java') ## TEST
      echo MooreMoore > java_class_name.txt
      echo "
        dm_gen_and_run:moore-moore,java:1/1/1/1,2/2/2/2,3/3/3/3,4/4/4/4
        dm_gen_and_run:moore-moore,java:5/5/5/5,5/5/5/5,6/6/6/6,7/7/7/7
        dm_gen_and_run:moore-moore,java:5/4/6/3,3/5/2/4,5/6/4/3,3/5/4/6
        dm_gen_and_run:moore-moore,java:5/2/5/3,5/2/5/3,5/2/5/3,5/2/5/3,
        dm_gen_and_run:moore-moore,java:x,x,x,x,x,x,x
        style_check
      "
      ;;
    '2025/dm/m3-defence-z5.cpp') ## TEST
      echo "
        c_safe_apis
        dm_gen_and_run:moore-moore,cpp:1/1/1/1,2/2/2/2,3/3/3/3,4/4/4/4
        dm_gen_and_run:moore-moore,cpp:5/5/5/5,5/5/5/5,6/6/6/6,7/7/7/7
        dm_gen_and_run:moore-moore,cpp:5/4/6/3,3/5/2/4,5/6/4/3,3/5/4/6
        dm_gen_and_run:moore-moore,cpp:5/2/5/3,5/2/5/3,5/2/5/3,5/2/5/3,
        dm_gen_and_run:moore-moore,cpp:x,x,x,x,x,x,x
        style_check
      "
      ;;
    '2025/dm/m3-defence-z5.scm') ## TEST
      echo "
        dm_gen_and_run:moore-moore,scm:1/1/1/1,2/2/2/2,3/3/3/3,4/4/4/4
        dm_gen_and_run:moore-moore,scm:5/5/5/5,5/5/5/5,6/6/6/6,7/7/7/7
        dm_gen_and_run:moore-moore,scm:5/4/6/3,3/5/2/4,5/6/4/3,3/5/4/6
        dm_gen_and_run:moore-moore,scm:5/2/5/3,5/2/5/3,5/2/5/3,5/2/5/3,
        dm_gen_and_run:moore-moore,scm:x,x,x,x,x,x,x
        style_check
      "
      ;;
  esac
}


tests_for_cc_ofp() {
  # Комментарии "## TEST" обязательны, по ним грепаются имена тестов
  case "$1" in
    kk-lab?.?-report.md)       ## TEST
      echo "
        style_check
        markdown_gen
      "
      ;;
    2024-kk/lab?.?-report.md)  ## TEST
      echo "
        style_check
        markdown_gen
      "
      ;;
    2025/kk/lab?.?.md)         ## TEST
      echo "
        style_check
        markdown_gen
      "
      ;;
    2026/kk/lab?.?.md)         ## TEST
      echo "
        style_check:report_header
        markdown_gen
      "
      ;;
    kk-rk?-report.md)          ## TEST
      echo "
        style_check
        markdown_gen
      "
      ;;
    ofp-lab?-report.md)        ## TEST
      echo "
        style_check
        markdown_gen
      "
      ;;
    2024-ofp/lab?-report.md)   ## TEST
      echo "
        style_check
        markdown_gen
      "
      ;;
    2025/ofp/lab?.md)   ## TEST
      echo "
        style_check
        markdown_gen
      "
      ;;
    2026/ofp/lab?.md)   ## TEST
      echo "
        style_check:report_header
        markdown_gen
      "
      ;;
    plai-lect?.md)             ## TEST
      echo "
        style_check
        markdown_gen
      "
      ;;
    plai-lab?.md)              ## TEST
      echo "
        style_check
        markdown_gen
      "
      ;;
    2024-plai/lab?.md)         ## TEST
      echo "
        style_check
        markdown_gen
      "
      ;;
    2025/plai/lab?.md)         ## TEST
      echo "
        style_check
        markdown_gen
      "
      ;;
    2026/plai/lab?.md)         ## TEST
      echo "
        style_check:report_header
        markdown_gen
      "
      ;;
    plai-report.md)            ## TEST
      echo "
        style_check
        markdown_gen
      "
      ;;
  esac
}


tests_for_fp_tins() {
  # Комментарии "## TEST" обязательны, по ним грепаются имена тестов
  case "$1" in
    '2024-fp/lab1.md')   ## TEST
      echo "
        style_check
        markdown_gen
      "
      ;;
    '2024-fp/lab2.md')   ## TEST
      echo "
        style_check
        markdown_gen
      "
      ;;
    '2024-fp/lab1a.md')   ## TEST
      echo "
        style_check
        markdown_gen
      "
      ;;
    '2024-fp/lab3.md')   ## TEST
      echo "
        style_check
        markdown_gen
      "
      ;;
    '2024-fp/lab4.md')   ## TEST
      echo "
        style_check
        markdown_gen
      "
      ;;
    '2024-fp/lab5.md')   ## TEST
      echo "
        style_check
        markdown_gen
      "
      ;;
    '2024-fp/lab6a.md')   ## TEST
      echo "
        style_check
        markdown_gen
      "
      ;;
    '2024-fp/lab6b.md')   ## TEST
      echo "
        style_check
        markdown_gen
      "
      ;;
    '2024-fp/lab7.md')   ## TEST
      echo "
        style_check
        markdown_gen
      "
      ;;
    '2024-tins/lab1.md')   ## TEST
      echo "
        style_check
        markdown_gen
      "
      ;;
    '2024-tins/hw2.md')   ## TEST
      echo "
        style_check
        markdown_gen
      "
      ;;
    '2024-tins/hw3.md')   ## TEST
      echo "
        style_check
        markdown_gen
      "
      ;;
    '2024-tins/hw4.md')   ## TEST
      echo "
        style_check
        markdown_gen
      "
      ;;
    '2024-tins/hw5.md')   ## TEST
      echo "
        style_check
        markdown_gen
      "
      ;;
  esac
}


missnamed_tests_for() {
  echo "missnamed:$1 $(tests_for $1)"
}


mytimeout() {
  touch input.txt
  ( ulimit -d $ULIMIT_MEM; "$@" < input.txt > output.txt ) &
  CHILD=$!

  N=30
  while kill -0 "$CHILD" 2>/dev/null; do
    if [[ "$N" -eq 0 ]]; then
      echo pkill -9 -P "$CHILD"
      pkill -9 -P "$CHILD"
      echo kill -9 "$CHILD"
      kill -9 "$CHILD"
      echo Время ожидания вышло. Вероятно, Ваша программа зависла
      echo или имеет неправильную алгоритмическую сложность.
      return 1
    else
      sleep 1
      kill -0 "$CHILD" 2>/dev/null && echo Ожидание $N...
      N=$((N - 1))
    fi
  done
  wait -n $CHILD
  RET=$?
  CHILD=""
  return $RET
}


killchild() {
  if [[ -n "$CHILD" ]]; then
    pkill -9 -P $$
  fi
}


trap 'errorexit' SIGINT
trap 'errorexit' SIGTERM


errorexit() {
  killchild
  echo
  echo Выполнение тестов было прервано, вероятно по таймауту.
  exit 1
}


genargs() {
  [[ -e input-args.txt ]] && cat input-args.txt
}


display_input() {
  if [[ -e input-args.txt ]]; then
    echo ./"$EXE" $(genargs) > run.sh
    display_file run.sh "Командная строка запуска"
    rm -f run.sh
  else
    display_file input.txt "Входные данные"
  fi
}


gen_and_run_opt() {
  GCC_FLAGS="$GCC_FLAGS -O3" gen_and_run "$1" "$2" "$3"
}


gen_and_run() {
  echo "$(date):   Компиляция..."
  make_exe "$1" || return 1
  parameter="$3"
  if [[ -z "$3" ]]; then
    GENERATOR="$TASKS/${1%.c}/gen_and_run.py"
    parameter="$2"
  elif grep -q "/" <<< "$2" && [[ -e "$2" ]]; then
    GENERATOR="$2"
  else
    GENERATOR="$LIBS/gen-test-$2-c.py"
  fi
  VGLOG=valgrind-run.log
  for MODE in $(tr ',' ' ' <<< "$parameter"); do
    echo "$(date):   Генерация тестов для $1 в режиме $MODE..."
    PYTHONPATH="$LIBS" "$GENERATOR" $MODE

    echo "$(date):   Запуск теста..."
    FAILED=false
    if [[ -e mem_limit.txt ]]; then
      ULIMIT_MEM=$(cat mem_limit.txt)
      if ! mytimeout catchsegv ./"$EXE" $(genargs)
      then
        echo Программа завершилась аварийно.
        FAILED=true
      fi
    else
      if ! mytimeout valgrind $VGFLAGS --log-file="$VGLOG" ./"$EXE" $(genargs)
      then
        echo Программа завершилась аварийно.
        FAILED=true
      fi
    fi

    if ! "$LIBS/same-values.py" expected-output.txt output.txt; then
      echo Вывод не совпадает с ожидаемым.
      FAILED=true
    fi

    if "$FAILED"; then
      display_input
      display_file output.txt "Вывод вашей программы"
      display_file expected-output.txt "Ожидаемый вывод"
    fi

    if [[ -s "$VGLOG" ]]; then
      echo Обнаружены ошибки доступа к памяти.
      display_file "$VGLOG" "Отчёт valgrind"
      if ! "$FAILED"; then
        display_input
        display_file output.txt "Вывод вашей программы (совпадает с ожидаемым)"
      fi
      FAILED=true
    fi
    rm -f "$VGLOG"

    if "$FAILED" && [[ -e comment.txt ]]; then
      display_file comment.txt "Комментарий"
      rm -f comment.txt
    fi

    "$FAILED" && return 1
    echo "$(date):   Успешно!"
    rm -f mem_limit.txt
  done

  rm -f "$EXE" "$VGLOG" {input,input-args,output,expected-output,comment}.txt
}


save_attach() {
  mkdir -p attach || die "mkdir -p attach"
  BASENAME="$(basename "$1")"
  NAME="$BASENAME"
  NO=1
  while [[ -e "attach/$NAME" ]] && ! cmp "attach/$NAME" "$1" > /dev/null; do
    NAME="$(sed 's/^\(.*\)\(\.\S\+\)$/\1-'$NO'\2/' <<< "$BASENAME")"
    NO=$((NO+1))
  done
  cp "$1" "attach/$NAME" || die "Save attach $1 to attach/$NAME"
  echo "$NAME"
}


display_file() {
  SIZE=$(stat --format=%s "$1")

  if [[ $SIZE -gt 900000 ]]; then
    mkdir -p gzip.tmp
    cp "$1" gzip.tmp
    gzip "gzip.tmp/$1"
    echo "$2 (вложен в письмо) — $(save_attach "gzip.tmp/$1.gz")"
    rm -rf gzip.tmp
  elif [[ $SIZE -gt 1000 ]]; then
    echo "$2 (вложен в письмо) — $(save_attach "$1")"
  elif ! "$LIBS/valid-unicode.py" "$1"; then
    echo "$2 (вложен в письмо) — $(save_attach "$1")"
  elif "$LIBS/long-lines.py" $1; then
    echo "$2 (вложен в письмо) — $(save_attach "$1")"
  elif [[ -n "$FORCE_ATTACH" ]]; then
    echo "$2 (вложен в письмо) — $(save_attach "$1")"
  else
    echo $2:
    echo "$BAR"
    cat $1
    echo "$BAR"
    if ! "$LIBS/ascii-only.py" "$1"; then
      echo "$2 также вложен в письмо — $(save_attach "$1")"
    elif grep -q "#!/bin/bash" "$1"; then
      echo "$2 также вложен в письмо — $(save_attach "$1")"
    fi
    echo
  fi
}


missnamed() {
  echo "...файл должен был называться $2 :-)" > message.tmp
  cp "$1" "$2"
}


call_external_function() {
  TASK="$2"
  TEST="test_$TASK"
  cp "$LIBS/$TEST.c" .
  VGLOG=valgrind-call.log

  prepare_includes "$1" || return 1
  prepare_includes "$LIBS/$TEST.c" || return 1

  echo '#!/bin/bash' > make.sh
  echo >> make.sh
  echo "gcc $GCC_FLAGS -Dmain=niam -c \"$1\" -o \"$TASK.o\"" >> make.sh
  echo "gcc $GCC_FLAGS -o \"$TEST\" \"$TEST.c\" \"$TASK.o\" $LD_FLAGS" \
    >> make.sh
  chmod +x make.sh

  ./make.sh
  if [[ ! -e "$TASK.o" ]] || [[ ! -e "$TEST" ]]; then
    echo Компиляция $TASK.c завершилась с ошибками
    display_file make.sh "Сценарий сборки"
    display_file "$TEST.c" "Тестовая обёртка"
    return 1
  fi

  FAILED=false
  if ! mytimeout valgrind $VGFLAGS --log-file="$VGLOG" "./$TEST"; then
    mv output.txt output-call.txt
    echo Программа завершилась аварийно либо тесты не прошли.
    display_file output-call.txt "Вывод тестовой обёртки"
    display_file make.sh "Сценарий сборки"
    display_file "$TEST.c" "Тестовая обёртка"
    FAILED=true
    if [[ -s "$VGLOG" ]]; then
      echo Обнаружены ошибки доступа к памяти.
      display_file "$VGLOG" "Отчёт valgrind"
    fi
  elif [[ -s "$VGLOG" ]]; then
    echo Обнаружены ошибки доступа к памяти.
    display_file make.sh "Сценарий сборки"
    display_file "$TEST.c" "Тестовая обёртка"
    display_file "$VGLOG" "Отчёт valgrind"
    FAILED=true
  fi

  if "$FAILED"; then
    mkdir -p attach
    find . -name '*.h' | while read INC; do
      cp "$INC" attach
    done
    return 1
  fi

  rm -f make.sh "test_$TASK"* "$VGLOG" *.o {input,output}.txt *.h
}

gen_and_call() {
  MODES="$3"
  if [[ -z "$3" ]]; then
    GENERATOR="$TASKS/${1%.c}/gen_and_call.py"
    MODES="$2"
  elif grep -q "/" <<< "$2" && [[ -e "$2" ]]; then
    GENERATOR="$2"
  else
    GENERATOR="$LIBS/gen-test-$2-cc.py"
  fi

  TASK="$(basename "$1" .c)"
  TEST="test_$TASK"
  for MODE in $(tr ',' ' ' <<< "$MODES"); do
    PYTHONPATH="$LIBS" "$GENERATOR" $MODE > "$TEST.c"
    VGLOG=valgrind-call.log

    prepare_includes "$1" || return 1
    prepare_includes "$TEST.c" || return 1

    echo '#!/bin/bash' > make.sh
    echo >> make.sh
    echo "gcc $GCC_FLAGS -Dmain=niam -c \"$1\" -o \"$TASK.o\"" >> make.sh
    echo "gcc $GCC_FLAGS -o \"$TEST\" \"$TEST.c\" \"$TASK.o\" $LD_FLAGS" \
      >> make.sh
    chmod +x make.sh

    ./make.sh
    if [[ ! -e "$TASK.o" ]] || [[ ! -e "$TEST" ]]; then
      echo Компиляция $TASK.c завершилась с ошибками
      display_file make.sh "Сценарий сборки"
      display_file "$TEST.c" "Тестовая обёртка"
      return 1
    fi

    FAILED=false
    if ! mytimeout valgrind $VGFLAGS --log-file="$VGLOG" "./$TEST"; then
      mv output.txt output-call.txt
      echo Программа завершилась аварийно либо тесты не прошли.
      display_file output-call.txt "Вывод тестовой обёртки"
      display_file make.sh "Сценарий сборки"
      display_file "$TEST.c" "Тестовая обёртка"
      FAILED=true
      if [[ -s "$VGLOG" ]]; then
        echo Обнаружены ошибки доступа к памяти.
        display_file "$VGLOG" "Отчёт valgrind"
      fi
    elif [[ -s "$VGLOG" ]]; then
      echo Обнаружены ошибки доступа к памяти.
      display_file make.sh "Сценарий сборки"
      display_file "$TEST.c" "Тестовая обёртка"
      display_file "$VGLOG" "Отчёт valgrind"
      FAILED=true
    fi

    if "$FAILED"; then
      mkdir -p attach
      find . -name '*.h' | while read INC; do
        cp "$INC" attach
      done
      return 1
    fi
  done

  rm -f make.sh "test_$TASK"* "$VGLOG" *.o {input,output}.txt *.h
}

demo_run() {
  echo "$(date): Компиляция..."
  make_exe "$1" || return 1
  GENERATOR="$LIBS/gen-test-$2-c.py"

  ALL_FAILED=false
  DEMO_NO=1
  for MODE in $(tr ',' ' ' <<< "$3"); do
    INPUT=input-"$DEMO_NO".txt
    OUTPUT=output-"$DEMO_NO".txt
    EXPECTED=expected-output-"$DEMO_NO".txt
    VGLOG=valgrind-run-"$DEMO_NO".txt

    echo "$(date):   Генерация тестов для $1 в режиме $MODE..."
    "$GENERATOR" $MODE

    echo "$(date):   Демонстрационный запуск..."
    cp input.txt "$INPUT"
    display_file "$INPUT" "На stdin поданы следующие входные данные"
    FAILED=false
    if ! mytimeout valgrind $VGFLAGS --log-file="$VGLOG" ./"$EXE"; then
      echo Программа завершилась аварийно.
      FAILED=true
    fi
    cp output.txt "$OUTPUT"
    display_file "$OUTPUT" "Вывод вашей программы"

    if "$FAILED"; then
      cp expected-output.txt "$EXPECTED"
      display_file "$EXPECTED" "Предполагалось, что вывод мог быть таким"
    fi

    if [[ -s "$VGLOG" ]]; then
      echo Обнаружены ошибки доступа к памяти.
      display_file "$VGLOG" "Отчёт valgrind"
      FAILED=true
    fi

    if "$FAILED"; then
      ALL_FAILED=true
    else
      echo "$(date):   Успешно!"
    fi
    DEMO_NO=$((DEMO_NO + 1))
  done
  ln output.txt message.txt

  "$ALL_FAILED" && return 1
  rm -f "$EXE" valgrind-run*.log {input,output,expected-output}*.txt
}


frame_test() {
  echo "$(date): Компиляция..."
  make_exe "$1" || return 1

  ALL_FAILED=false
  TEST_NO=1
  while read ARGS; do
    OLD_IFS="$IFS"
    IFS='|' ARGS=(./"$EXE" $ARGS)
    IFS="$OLD_IFS"
    OUTPUT=output-"$TEST_NO".txt
    EXPECTED=expected-output-"$TEST_NO".txt
    VGLOG=valgrind-run-"$TEST_NO".txt

    echo "$(date): Запуск '${ARGS[@]}':"
    FAILED=false
    if ! mytimeout valgrind $VGFLAGS --log-file="$VGLOG"  "${ARGS[@]}"
    then
      echo Программа завершилась аварийно.
      FAILED=true
    fi
    mv output.txt "$OUTPUT"
    display_file "$OUTPUT" "Вывод вашей программы"

    ARGS[0]="$LIBS/frame.py"
    "${ARGS[@]}" > "$EXPECTED"
    if ! "$LIBS/frame.py" --check "$OUTPUT" "$EXPECTED"; then
      echo Вывод не совпадает с ожидаемым.
      FAILED=true
    fi

    if "$FAILED"; then
      display_file "$EXPECTED" "Ожидаемый вывод"
    fi

    if [[ -s "$VGLOG" ]]; then
      echo Обнаружены ошибки доступа к памяти.
      display_file "$VGLOG" "Отчёт valgrind"
      FAILED=true
    fi

    if "$FAILED"; then
      ALL_FAILED=true
    else
      echo Тест пройден!
      echo
    fi
  done < <(cat "$LIBS/frame.tests")

  if "$ALL_FAILED"; then
    echo Были неудачные запуски
    return 1
  fi

  rm -f "$EXE" valgrind-run*.log {input,output,expected-output}*.txt
}


style_check() {
  "$LIBS/style-long-lines.py" "$1" || return 1

  if [[ "$1" == *.c ]]; then
    if egrep -Hn '[{][^}]*;' "$1"; then
      echo '«{» должна располагаться в конце строчки'
      return 1
    fi

    if egrep -Hn ';\s*[}]' "$1"; then
      echo '«}» должна располагаться в начале строчки'
      return 1
    fi

    if egrep -Hniw '\w*t+e?+m+p+\w*' "$1"; then
      echo 'Переименовывайте переменную «temp»'
      return 1
    fi

    if egrep -Hniw '\w*geciciyer\w*' "$1"; then
      echo 'Переименовывайте переменную «temp»'
      return 1
    fi

    if egrep -Hniw '\w*la(la)+\w*' "$1"; then
      echo 'Переименовывайте переменную «temp»'
      return 1
    fi

    if egrep -Hniw 'flag' "$1"; then
      echo 'Переименовывайте переменную «flag»'
      return 1
    fi

    if egrep -Hni $'[ \t]+\r?$' "$1"; then
      echo 'Удаляйте пробелы на концах строчек'
      return 1
    fi

    if egrep -Hniw '[!]\s*(strn?|mem)cmp' "$1"; then
      echo 'Не надо так сравнивать, правильнее strcmp(…) == 0.'
      echo 'Знак между strcmp(x, y) и 0' \
        'означает отношение между x и y:'
      echo '     strcmp(x, y) < 0 означает x < y,'
      echo '     strcmp(x, y) == 0 означает x == y и т.д.'
      return 1
    fi

    if egrep -Hniw '(str|mem)cmp\s*\(([^()]|\([^()]*\))*\)\s*[^<>=! \t;]' "$1"; then
      echo 'Не надо так сравнивать, правильнее strcmp(…) ‹знак› 0.'
      echo 'Знак между strcmp(x, y) и 0' \
        'означает отношение между x и y:'
      echo '     strcmp(x, y) < 0 означает x < y,'
      echo '     strcmp(x, y) == 0 означает x == y и т.д.'
      return 1
    fi
  fi

  if [[ "$2" = "report_header" ]]; then
    "$LIBS/style-header.py" "$1" || return 1
  fi
}


redudand_brackets() {
  if egrep -Hn '\(\w+->\w+\)(\[|\+\+|--|->|\.)' "$1"; then
    echo Убирайте избыточные скобки: \
      $(egrep -o '\(\w+->\w+\)(\[|\+\+|--|->|\.)' "$1" \
        | head -1 \
        | sed 's/(\([^)]\+\))\(\[\|++\|--\|->\|\.\)/(\1)\2 → \1\2/')
    return 1
  fi

  if egrep -Hn '\(\*\w+\)\.' "$1"; then
    echo Убирайте избыточные скобки: \
      $(egrep -o '\(\*\w+\)\.\w+' "$1" \
        | head -1 \
        | sed 's/(\*\([^)]\+\))\.\([a-zA-Z]\+\)/(*\1).\2 → \1->\2/')
    return 1
  fi

  return 0
}


markdown_gen() {
  SOURCE="$1"
  BASE=$(basename "$SOURCE" .md)
  PDF="$BASE.pdf"

  if ! "$LIBS/extract-graphviz.py" "$SOURCE"; then
    return 1
  fi

  pandoc \
    --pdf-engine=xelatex \
    -V 'mainfont:Liberation Serif' \
    -V 'monofont:Liberation Mono' \
    "$SOURCE" -o "$PDF"
  RETCODE=$?

  if [[ "$RETCODE" -eq 0 && -e "$PDF" ]]; then
    echo "$PDF вложен в письмо — $(save_attach "$PDF")" > message.tmp
    rm "$PDF"
  else
    echo "Не удалось сгенерировать PDF"
    return 1
  fi

  rm -f *.dot *.png
}


scheme_run() {
  SOURCE="$1"
  TASK="$2"
  KEYWORD="$3"
  OPT="$4"

  if ! scheme_implemented "$SOURCE" "$KEYWORD"; then
    if [ "$OPT" = "opt" ]; then
      echo "  Решение "$3" не найдено, задача/ачивка не выполнялась." \
        >> message.tmp
      return 0
    else
      echo "  ❌Решение "$3" не найдено, задача/ачивка не выполнялась"
      return 1
    fi
  fi

  TEST="test_$TASK.scm"
  cp "$LIBS/unit-test.scm" .
  cp "$LIBS/trace.scm" .

  COOKIE="$RANDOM"
  sed "s|COOKIE|$COOKIE|g" "$LIBS/$TEST" > "$TEST"

  scheme_set_param cookie "$COOKIE"
  scheme_set_param test "$TEST"

  FAILED=false

  echo "$(date):   Запуск теста $TEST..."
  if ! mytimeout plt-r5rs "$LIBS/sandbox.scm"; then
    echo Программа завершилась аварийно.
    FAILED=true
  fi

  if [[ ! -e "succeed.txt" ]]; then
    echo Тесты завершились аварийно.
    FAILED=true
  fi

  if "$FAILED"; then
    display_file output.txt "Вывод вашей программы и тестовой обёртки"
    display_file "$TEST" "Тестовая обёртка"
    return 1
  fi
  echo "$(date):   Успешно!"
  echo "  ✔Задание выполнено!" >> message.tmp
  rm -f "$TEST" {input,output,succeed}.txt unit-test.scm param.scm
}


scheme_implemented() {
  "$LIBS/all-words.rkt" < "$1" | sort -u > symbols.tmp
  RETCODE=0
  for feature in $(tr '+' ' ' <<< "$2"); do
    if ! grep -aq "^$feature$" symbols.tmp; then
      RETCODE=1
    fi
  done
  return "$RETCODE"
}


scheme_set_param() {
  echo "(define param-$1 \"$2\")" >> param.scm
}


scheme_gen_and_run() {
  SOURCE="$1"
  TASK="$2"
  KEYWORD="$3"
  PARAMS="$4"
  OPT="$5"

  if ! scheme_implemented "$SOURCE" "$KEYWORD"; then
    if [ "$OPT" = "opt" ]; then
      echo "  Решение "$3" не найдено, задача/ачивка не выполнялась." \
        >> message.tmp
      return 0
    else
      echo "  ❌Решение "$3" не найдено, задача/ачивка не выполнялась"
      return 1
    fi
  fi

  GENERATOR="$LIBS/gen-test-$2-scm.py"
  TEST="test_$TASK.scm"
  cp "$LIBS/unit-test.scm" .

  COOKIE="$RANDOM"
  sed "s|COOKIE|$COOKIE|g" "$LIBS/$TEST" > "$TEST"

  scheme_set_param cookie "$COOKIE"
  scheme_set_param test "$TEST"

  for MODE in $(tr ',' ' ' <<< "$PARAMS"); do
    echo "$(date):   Генерация тестов для $SOURCE в режиме $MODE..."
    "$GENERATOR" $MODE

    echo "$(date):   Запуск теста..."
    FAILED=false
    if ! mytimeout plt-r5rs "$LIBS/sandbox.scm"; then
      echo Программа завершилась аварийно.
      FAILED=true
    fi

    if [[ ! -e "succeed.txt" ]]; then
      echo Тесты завершились аварийно.
      FAILED=true
    fi

    if "$FAILED"; then
      display_input
      display_file output.txt "Вывод вашей программы и тестовой обёртки"
      display_file "$TEST" "Тестовая обёртка"
      FORCE_ATTACH=true display_file expected-output.scm "Ожидаемый вывод"
    fi

    if [[ -e comment.txt ]]; then
      display_file comment.txt "Комментарий"
      rm -f comment.txt
    fi
    rm -f {input,succeed}.txt expected-output.scm

    "$FAILED" && return 1
    echo "$(date):   Успешно!"
  done

  echo "  ✔Задание выполнено!" >> message.tmp
  rm -f "$TEST" output.txt {unit-test,param}.scm
}


scheme_check_gracket() {
  if grep -q 'GRacket editor format' "$1"; then
    echo
    echo "  Присланный файл не является простым текстовым исходником Scheme,"
    echo "  а имеет формат 'GRacket editor format', который не поддерживается"
    echo "  роботом-тестировщиком."
    echo
    echo "  Чтобы сконвертировать его в обычный формат, выберите в меню"
    echo "  File  →  Save Other  →  Save Definition as Test..."
    echo

    echo none > "$1"

    return 1
  fi
}


scheme_check_complexity() {
  OLAT=Oo
  OCYR=Оо
  if ! egrep -q ';.*['"$OLAT$OCYR"'][(].*[)]' "$1"; then
    echo "  Отсутствуют оценки асимптотической сложности (O-оценки)."
    echo "  Добавьте, пожалуйста, комментарии с формулами O(…)."
    return 1
  fi
}


go_safe_apis() {
  "$BIN/go_check_api" "$1" "$2" > aborted.tmp
}


go_merge_seq_sync_only() {
  "$BIN/go_merge_seq_sync" "$1" > aborted.tmp
}


compiler_version_go() {
  echo Версия компилятора go:
  echo $BAR
  go version
  echo $BAR
}


compiler_version_java() {
  echo Версия компилятора и виртуальной машины Java:
  echo $BAR
  javac -version
  echo $BAR
  java -version
  echo $BAR
}


compiler_version_cpp() {
  echo Версия компилятора C++:
  echo $BAR
  g++ --version
  echo $BAR
}


compiler_version_scm() {
  echo Используется модуль plt-r5rs из Racket’а версии:
  echo $BAR
  racket --version
  echo $BAR
}


dm_demo_run() {
  FAILED=false
  compiler_version_go

  echo "$(date):   Запуск теста..."
  if ! mytimeout go run "$1"; then
    echo Программа завершилась аварийно.
    FAILED=true
  fi

  if "$FAILED"; then
    echo Командная строка запуска:
    echo $BAR
    echo go run "$1"
    echo $BAR
    echo
    display_file output.txt "Вывод вашей программы"
  fi

  "$FAILED" && return 1
  rm -f {input,output}.txt
}


dm_gen_unit_test_go() {
  compiler_version_go
  SRC=$(basename "$1")
  cp "$1" "$SRC"

  for MODE in $(tr ',' ' ' <<< "$3"); do
    echo "$(date):   Генерация модульного теста для $1 в режиме $MODE..."
    "$LIBS/dm/gen-test-${2}.py" "$MODE"

    echo "$(date):   Запуск теста..."
    FAILED=false
    if ! mytimeout go test -timeout 29s "$SRC" "${2}_test.go"; then
      echo Программа завершилась аварийно.
      FAILED=true
    fi

    if "$FAILED"; then
      echo Командная строка запуска:
      echo $BAR
      echo go test -timeout 29s "$SRC" "${2}_test.go"
      echo $BAR
      echo
      display_file "${2}_test.go" "Модульный тест для запуска"
      display_file output.txt "Вывод запуска модульного теста"
    fi

    "$FAILED" && return 1
  done

  rm -f {input,output}.txt "${2}_test.go"
}


dm_gen_and_run() {
  echo "$(date):   Компиляция..."
  parameter="$3"
  if [[ -z "$3" ]]; then
    LANG=go
    CMP=values
    GENERATOR="$TASKS/${1%.go}/gen_and_run.py"
    parameter="$2"
  else
    IFS=',' read TASK LANG CMP <<< "$2"
    if [[ -z "$TASK" ]]; then
      GENERATOR="$TASKS/${1%.*}/gen_and_run.py"
    else
      GENERATOR="$LIBS/dm/gen-test-$TASK.py"
    fi
    if [[ -z "$LANG" ]]; then
      LANG=go
    fi
    if [[ -z "$CMP" ]]; then
      CMP=values
    fi
  fi

  "compiler_version_$LANG"
  "dm_make_exe_$LANG" "$1" || return 1

  for MODE in $(tr ',' ' ' <<< "$parameter"); do
    echo "$(date):   Генерация тестов для $1 в режиме $MODE..."
    rm -f comment.{txt,dot}
    export PYTHONPATH="$LIBS/dm"
    PYTHONPATH="$LIBS/dm" "$GENERATOR" $MODE
    while
      "$GENERATOR" $MODE
      ! ( [[ -e input.txt ]] && [[ -e expected-output.txt ]] )
    do
      :
    done

    echo "$(date):   Запуск теста..."
    FAILED=false
    mytimeout ./"$EXE" $(genargs)
    RETCODE=$?
    if [[ $RETCODE -ne 0 ]]; then
      echo "Программа завершилась аварийно (код возврата $RETCODE)"
      FAILED=true
    fi

    dd if=output.txt of=output-cut.txt bs=1M count="$MAX_OUT_MB" 2> /dev/null
    if ! cmp -s output.txt output-cut.txt; then
      echo "Вывод вашей программы превышает "$MAX_OUT_MB" Мбайт, вывод обрезан."
      mv output-cut.txt output.txt
      FAILED=true
    else
      rm -rf output-cut.txt
    fi

    if ! "$LIBS/same-$CMP.py" expected-output.txt output.txt; then
      echo Вывод не совпадает с ожидаемым.
      FAILED=true
    fi

    if "$FAILED"; then
      display_input
      display_file output.txt "Вывод вашей программы"
      display_file expected-output.txt "Ожидаемый вывод"
      [[ -e comment.txt ]] && display_file comment.txt "Комментарий"
      if [[ -e comment.dot ]]; then
        dot comment.dot -Tpng -o comment.png
        display_file comment.dot "Комментарий"
        display_file comment.png "Граф"
      fi
    fi

    "$FAILED" && return 1
    echo "$(date):   Успешно!"
  done

  # Java при запуске создаёт дочерние процессы. Если программа зависает,
  # kill убивает родительский процесс, оставляя детей сиротами. Убиваем сирот.
  if [[ "$LANG" = 'java' ]]; then
     echo pkill --parent=1 '^java$'
     pkill --parent="$(pgrep -d, '^init$')" '^java$'
  fi

  rm -f {input,input-args,output,expected-output,comment}.txt comment.dot
  rm -f "$EXE" *.class dm.policy param.scm
}


dm_make_exe_go() {
  EXE="$(basename "$1" .go)"
  go build -o "$EXE" "$1"
}


dm_make_exe_java() {
  if [[ -e java_class_name.txt ]]; then
    SRC="$(cat java_class_name.txt)".java
    cp "$1" "$SRC"
  else
    SRC="$1"
  fi

  EXE="$(basename "$SRC" .java)"

  javac -Xlint:unchecked -encoding utf8 "$SRC"
  if [[ ! -e "$EXE.class" ]]; then
    echo Файл "$EXE.class" не создан, \
      возможно отсутствует класс "$EXE" в исходнике
    return 1
  fi

  sed "s|@WORKDIR@|$WORKDIR|g" "$LIBS/dm/dm.policy.template" > dm.policy

  (
    echo '#!/bin/bash'
    echo
    echo "java -Djava.security.manager -Djava.security.policy==dm.policy $EXE"
  ) > "$EXE"
  chmod +x "$EXE"
}


dm_make_exe_scm() {
  EXE="$(basename "$1" .scm)"
  scheme_set_param test "$1"
  cp "$LIBS"/dm/define-{struct,data}.scm .

  (
    echo '#!/bin/bash'
    echo
    echo rm -f succeed.txt
    echo "plt-r5rs \"$LIBS/dm/sandbox.scm\""
    echo "[[ -e succeed.txt ]] || return 1"
  ) > "$EXE"
  chmod +x "$EXE"
}


dm_make_exe_cpp() {
  EXE="$(basename "$1" .cpp)"

  g++ $GXX_FLAGS -o "$EXE" "$1" $LD_FLAGS
  [[ -e "$EXE" ]] || return 1
}


dm_arith_special_test() {
  compiler_version_go

  echo
  echo 'Данная программа должна читать выражение из командной строки'
  echo '(в Go — os.Argv[1]), а значения переменных — со стандартного ввода.'
  echo
  echo 'При чтении переменных она не должна ничего запрашивать (вроде'
  echo '«Введите значение переменной baz=»), просто молча вызывается fmt.Scanf.'
  echo
  echo 'Переменные вводятся в порядке их появления в выражении (например,'
  echo 'для a + b + a + c, переменные должны запрашиваться в порядке a, b, c).'
  echo

  for MODE in $(tr ',' ' ' <<< "$2"); do
    echo "$(date):   Генерация тестов для $1 в режиме $MODE..."
    "$LIBS/dm/gen-test-arith-spec.py" $MODE
    BASENAME="$(basename "$1" .go)"
    EXE="$BASENAME"
    sed -i "s|@BASENAME@|$BASENAME|g" run-arith.sh
    chmod +x run-arith.sh

    echo "$(date):   Запуск теста..."
    FAILED=false
    if ! mytimeout ./run-arith.sh; then
      echo Программа завершилась аварийно.
      FAILED=true
    fi

    if ! "$LIBS/same-values.py" expected-output.txt output.txt; then
      echo Вывод не совпадает с ожидаемым.
      FAILED=true
    fi

    if "$FAILED"; then
      display_input
      display_file run-arith.sh "Скрипт компиляции и запуска"
      display_file output.txt "Вывод вашей программы"
      display_file expected-output.txt "Ожидаемый вывод"
    fi

    "$FAILED" && return 1
    echo "$(date):   Успешно!"
  done

  rm -f "$EXE" run-arith.sh {input,output,expected-output}.txt
}


unknown_file() {
  echo "  Робот-проверяльщик не знает, что делать с этим файлом,"
  if [[ "$2" = "return" ]]; then
    echo "  поэтому возвращает его Вам."
    return 1
  else
    echo "  отправляет его преподавателю. Пускай он разбирается."
    return 0
  fi
}


main "$@"

# vim: set sw=2 expandtab: #
