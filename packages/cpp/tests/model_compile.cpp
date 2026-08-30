#include <string>

#include "dasp/Model.hpp"
#include "dasp/Validation.hpp"

int main() {
  dreamawake::dasp::Envelope<std::string> envelope;
  envelope.spec_version = "0.1";
  envelope.message_id = "01K3S94Y3FCQEC33BHE3G6EVDA";
  envelope.kind = "event.observed";
  envelope.source = "node:test";
  envelope.timestamp = "2026-08-17T12:00:00Z";
  envelope.payload = "{}";

  dreamawake::dasp::Transform transform{
      "frame:installation", {1.0, 2.0, 3.0}, {0.0, 0.0, 0.0, 1.0}};
  return envelope.payload_version == 1 &&
                 dreamawake::dasp::is_normalized(transform.rotation)
             ? 0
             : 1;
}
