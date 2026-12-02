/**
 * Debugging query for exercise C2: what does CodeQL think the sources and HTTP responses are?
 * If a response body you expect isn't listed, no XSS query can ever report it.
 * @kind table
 * @id prep/py/probe
 */

import python
import semmle.python.dataflow.new.DataFlow
import semmle.python.Concepts
import semmle.python.dataflow.new.RemoteFlowSources

from DataFlow::Node n, string kind
where
  exists(Http::Server::HttpResponse r |
    n = r.getBody() and kind = "response body, mimetype " + concat(r.getMimetype(), ",")
  )
  or
  n instanceof RemoteFlowSource and kind = "remote flow source"
select n, kind
