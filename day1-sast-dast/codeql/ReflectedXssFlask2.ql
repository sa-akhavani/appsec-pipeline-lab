/**
 * @name Reflected XSS (Flask 2 route shortcuts modeled)
 * @description The stock py/reflective-xss query, plus a model for @app.get/@app.post routes.
 * @kind path-problem
 * @problem.severity error
 * @security-severity 7.8
 * @precision high
 * @id prep/py/reflective-xss-flask2
 * @tags security
 *       external/cwe/cwe-079
 */

import python
import FlaskShortcuts
import semmle.python.security.dataflow.ReflectedXssQuery
import ReflectedXssFlow::PathGraph

from ReflectedXssFlow::PathNode source, ReflectedXssFlow::PathNode sink
where ReflectedXssFlow::flowPath(source, sink)
select sink.getNode(), source, sink, "Cross-site scripting vulnerability due to a $@.",
  source.getNode(), "user-provided value"
