/**
 * Teaches CodeQL that Flask 2's route shortcuts (@app.get, @app.post, ...) are routes.
 *
 * CodeQL 2.27.6 (python-all 7.2.11) only models @app.route and add_url_rule. With @app.get, the
 * view's return value is never treated as an HTTP response, so py/reflective-xss reports nothing,
 * and nothing tells you it didn't look.
 */

import python
import semmle.python.ApiGraphs
import semmle.python.frameworks.Flask

class FlaskShortcutRouteCall extends Flask::FlaskRouteSetup, DataFlow::CallCfgNode {
  FlaskShortcutRouteCall() {
    this =
      [Flask::FlaskApp::instance(), Flask::Blueprint::instance()]
          .getMember(["get", "post", "put", "patch", "delete"])
          .getACall()
  }

  override DataFlow::Node getUrlPatternArg() {
    result in [this.getArg(0), this.getArgByName("rule")]
  }

  override Function getARequestHandler() { node.getNode() = result.getADecorator() }
}
