{{- define "rbac-reader.name" -}}
{{- .Chart.Name -}}
{{- end -}}

{{- define "rbac-reader.fullname" -}}
{{- if contains .Chart.Name .Release.Name -}}
{{- .Release.Name | trunc 63 | trimSuffix "-" -}}
{{- else -}}
{{- printf "%s-%s" .Release.Name .Chart.Name | trunc 63 | trimSuffix "-" -}}
{{- end -}}
{{- end -}}

{{- define "rbac-reader.labels" -}}
helm.sh/chart: {{ printf "%s-%s" .Chart.Name .Chart.Version }}
app.kubernetes.io/name: {{ include "rbac-reader.name" . }}
app.kubernetes.io/instance: {{ .Release.Name }}
app.kubernetes.io/version: {{ .Chart.AppVersion | quote }}
app.kubernetes.io/component: reader
app.kubernetes.io/part-of: rbac-reader
app.kubernetes.io/managed-by: {{ .Release.Service }}
{{- end -}}

{{- define "rbac-reader.selectorLabels" -}}
app.kubernetes.io/name: {{ include "rbac-reader.name" . }}
app.kubernetes.io/instance: {{ .Release.Name }}
{{- end -}}
