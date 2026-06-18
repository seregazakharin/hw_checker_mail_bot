// идея отсюда: https://stackoverflow.com/questions/39617213/scala-what-is-the-generic-way-to-calculate-standard-deviation

class EquationSystem[T](a: ((T, T), (T, T)), b: (T, T)) (implicit num: Numeric[T] = null) {
  val ((a11, a12), (a21, a22)) = a
  val (b1, b2) = b
  
  def solve[S]()(implicit ops: EquationSystemOps[T, S]): Option[(S, S)] = {
    val d = num.minus(num.times(a11, a22), num.times(a21, a12))
    if (num.equiv(d, num.zero)) {
      None
    } else {
      val d1 = num.minus(num.times(b1, a22), num.times(a12, b2))
      val d2 = num.minus(num.times(a11, b2), num.times(b1, a21))
      Some((ops.div(d1, d), ops.div(d2, d)))
    }
  }
}

trait EquationSystemOps[T, S] {
  def div(a: T, b: T): S
}

class Ratio[T](val num: T, val denom: T) {
  override def toString: String =
    num.toString + "/" + denom.toString
}

object EquationSystemOps {
  implicit def float_ops[T](implicit frac: Fractional[T]): EquationSystemOps[T, T] =
    new EquationSystemOps[T, T] {
      def div(a: T, b: T): T = frac.div(a, b)
    }
    
  implicit def int_ops[T](implicit integral: Integral[T]): EquationSystemOps[T, Ratio[T]] =
    new EquationSystemOps[T, Ratio[T]] {
      def div(a: T, b: T): Ratio[T] = new Ratio(a, b)
    }
}


object Main extends App {
  val s1 = new EquationSystem(((2, 1), (3, 2)), (5, 3))
  val s2 = new EquationSystem(((3, 4), (2, 5)), (18, 19))
  val s3 = new EquationSystem(((2.0, 1.0), (3.0, 2.0)), (5.0, 3.0))
  val s4 = new EquationSystem(((2, 1), (4, 2)), (5, 3))
  println(s1.solve())
  println(s2.solve())
  println(s3.solve())
  println(s4.solve())

  val s5 = new EquationSystem((("a", "b"), ("c", "d")), ("e", "f"))
  /* Следующая строчка не компилируется */
  // println(s5.solve())
}
