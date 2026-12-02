export class SearchResultComponent {
  filterTable (queryParam: string) {
    // ruleid: angular-bypass-sanitizer
    this.searchValue = this.sanitizer.bypassSecurityTrustHtml(queryParam)
  }

  icon () {
    // ok: angular-bypass-sanitizer
    this.logo = this.sanitizer.bypassSecurityTrustHtml('<svg></svg>')
  }

  link (url: string) {
    // ruleid: angular-bypass-sanitizer
    this.href = this.sanitizer.bypassSecurityTrustUrl(url)
  }
}
