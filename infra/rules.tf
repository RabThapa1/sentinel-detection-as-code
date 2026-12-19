locals {
  detection_rules = fileset("${path.module}/../detections", "*.yml")

}

resource "azurerm_sentinel_alert_rule_scheduled" "ruleset" {
  for_each = local.detection_rules

  name = yamldecode(file("${path.module}/../detections/${each.value}")).name

  log_analytics_workspace_id = azurerm_log_analytics_workspace.la.id
  display_name               = yamldecode(file("${path.module}/../detections/${each.value}")).display_name
  severity                   = yamldecode(file("${path.module}/../detections/${each.value}")).severity
  query                      = yamldecode(file("${path.module}/../detections/${each.value}")).query
  description                = yamldecode(file("${path.module}/../detections/${each.value}")).description
  query_frequency            = yamldecode(file("${path.module}/../detections/${each.value}")).query_frequency
  query_period               = yamldecode(file("${path.module}/../detections/${each.value}")).query_period
  tactics                    = yamldecode(file("${path.module}/../detections/${each.value}")).tactics
  trigger_operator           = yamldecode(file("${path.module}/../detections/${each.value}")).trigger_operator
  trigger_threshold          = yamldecode(file("${path.module}/../detections/${each.value}")).trigger_threshold
}