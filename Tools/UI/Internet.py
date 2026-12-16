from Tools.Backend import Internet as backend

from .Schema import Action, Category, Field, Result, Row, Tool


def simple_tool(
    tool_id: str,
    name: str,
    input_tag: str,
    placeholder: str,
    action_label: str,
    run,
    result_tag: str,
    description: str = "",
    width: int = 500,
    height: int = 300,
) -> Tool:
    return Tool(
        id=tool_id,
        name=name,
        description=description,
        rows=[
            Row(
                fields=[Field(tag=input_tag, placeholder=placeholder, width=0)],
                actions=[Action("run", action_label, run)],
            )
        ],
        result=Result(tag=result_tag, height=0),
        width=width,
        height=height,
    )


CATEGORY = Category(
    name="Internet",
    icon="Assets/icons/globe.svg",
    tools=[
        simple_tool(
            "internet.find_name_servers",
            "Get Domain Nameservers",
            "internet.find_name_servers_domain_input",
            "Domain",
            "Find Nameservers",
            backend.search_domain_nameservers,
            "internet.find_name_servers_result_text",
            description="Grab the nameservers a domain is using.",
        ),
        simple_tool(
            "internet.find_cert_domains",
            "Connected Domain Finder (Certs)",
            "internet.find_cert_domains_ip_address_input",
            "IP Address/Domain",
            "Find Domains",
            backend.ip_cert_lookup,
            "internet.find_cert_domains_result_text",
            description="Find other domains that share a TLS cert.",
        ),
        simple_tool(
            "internet.domain_to_ip",
            "DNS Dump",
            "internet.domain_to_ip_domain_input",
            "Domain",
            "Dump DNS",
            backend.dns_dump,
            "internet.domain_to_ip_result_text",
            description="Dump the DNS records for a domain.",
        ),
        simple_tool(
            "internet.site_mapper",
            "Site Mapper",
            "internet.site_mapper_domain_input",
            "Domain",
            "Map Site",
            backend.site_mapper,
            "internet.site_mapper_result_text",
            description="Crawl a site and map out its pages.",
        ),
        Tool(
            id="internet.site_dump",
            name="Site Dumper",
            description="Download a copy of a site to a local folder.",
            rows=[
                Row(
                    fields=[
                        Field(
                            tag="internet.site_dump_url_input",
                            placeholder="Domain",
                            width=0,
                        )
                    ],
                    actions=[Action("run", "Dump Site", backend.site_dump)],
                ),
                Row(
                    fields=[
                        Field(
                            tag="internet.site_dump_dir_input",
                            placeholder="Output folder",
                            kind="folder",
                            width=0,
                        )
                    ]
                ),
            ],
            result=Result(tag="internet.site_dump_result_text", height=0),
            width=490,
            height=350,
        ),
        Tool(
            id="internet.tag_dumper",
            name="Tag Dumper",
            description="Save pages that contain a specific HTML tag.",
            rows=[
                Row(
                    fields=[
                        Field(
                            tag="internet.tag_dumper_url_input",
                            placeholder="URL",
                            width=0,
                        )
                    ],
                    actions=[Action("run", "Dump Tags", backend.tag_dumper)],
                ),
                Row(
                    fields=[
                        Field(
                            tag="internet.tag_dumper_output_input",
                            placeholder="Directory",
                            kind="folder",
                            width=0,
                        )
                    ]
                ),
            ],
            result=Result(tag="internet.tag_dumper_result_text", height=0),
        ),
        simple_tool(
            "internet.method_scanner",
            "Method Scanner",
            "internet.method_scanner_url_input",
            "URL",
            "Find Methods",
            backend.method_scanner,
            "internet.method_scanner_result_text",
            description="Check which HTTP methods a URL accepts.",
        ),
        Tool(
            id="internet.url_checker",
            name="URL Checker",
            description="Check a list of URLs for status codes and issues.",
            rows=[
                Row(
                    fields=[
                        Field(
                            tag="internet.url_checker_urls_input",
                            placeholder="URLs",
                            kind="multiline",
                            width=0,
                            height=200,
                        )
                    ]
                ),
                Row(
                    actions=[
                        Action(
                            "run",
                            "Check URLS",
                            backend.url_checker,
                            full_width=True,
                        )
                    ]
                ),
            ],
            result=Result(tag="internet.url_checker_result_text", height=0),
        ),
        simple_tool(
            "internet.website_info",
            "Website Info",
            "internet.website_info_url_input",
            "URL",
            "Find Info",
            backend.website_info,
            "internet.website_info_result_text",
            description="Gather headers, title and basic info about a site.",
        ),
        simple_tool(
            "internet.whois_search",
            "WHOIS Search",
            "internet.whois_search_domain_input",
            "Domain",
            "Lookup Domain",
            backend.whois_search,
            "internet.whois_search_result_text",
            description="Look up the registration details for a domain.",
        ),
        simple_tool(
            "internet.email_scrapper",
            "Email Scrapper",
            "internet.email_scrapper_url_input",
            "URL",
            "Scrape Emails",
            backend.email_scrapper,
            "internet.email_scrapper_result_text",
            description="Extract email addresses found on a page.",
        ),
        simple_tool(
            "internet.get_robots_txt",
            "Grab Robots.txt",
            "internet.get_robots_txt_url_input",
            "URL",
            "Get Robots.txt",
            backend.get_robots_txt,
            "internet.get_robots_txt_result_text",
            description="Fetch a site's robots.txt file.",
        ),
        simple_tool(
            "internet.get_all_cert_data",
            "Get All Cert Data (crt.sh)",
            "internet.get_all_cert_data_domain_input",
            "Domain",
            "Get Certs",
            backend.get_all_cert_data,
            "internet.get_all_cert_data_result_text",
            description="Pull every cert crt.sh has for a domain.",
        ),
        simple_tool(
            "internet.get_current_cert_data",
            "Get Current Cert Data",
            "internet.get_current_cert_data_domain_input",
            "Domain",
            "Get Certs",
            backend.get_current_cert_data,
            "internet.get_current_cert_data_result_text",
            description="Fetch the current TLS cert for a domain.",
        ),
    ],
)
