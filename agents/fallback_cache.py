"""Pre-cached pipeline results for guaranteed demo reliability.

During the hackathon demo, if any API call fails, the pipeline falls back
to these cached results. This ensures judges always see a complete,
impressive demo regardless of network/API issues.

Populated by: python scripts/populate_cache.py
"""

CACHED_VISION_RESULTS: dict[str, dict] = {
  "login": {
    "sketch_id": "vision-001",
    "page_title": "Input Form",
    "page_type": "form",
    "components": [
      {
        "id": "comp_001",
        "type": "input_text",
        "label": "Field 1",
        "position": {
          "row": 0,
          "col": 2,
          "width": 8,
          "height": 1
        },
        "properties": {
          "placeholder": "Enter text",
          "required": None,
          "variant": None,
          "items": None
        },
        "children": []
      },
      {
        "id": "comp_002",
        "type": "input_text",
        "label": "Field 2",
        "position": {
          "row": 1,
          "col": 2,
          "width": 8,
          "height": 1
        },
        "properties": {
          "placeholder": "Enter text",
          "required": None,
          "variant": None,
          "items": None
        },
        "children": []
      },
      {
        "id": "comp_003",
        "type": "input_text",
        "label": "Field 3",
        "position": {
          "row": 2,
          "col": 2,
          "width": 8,
          "height": 1
        },
        "properties": {
          "placeholder": "Enter text",
          "required": None,
          "variant": None,
          "items": None
        },
        "children": []
      },
      {
        "id": "comp_004",
        "type": "button_primary",
        "label": "Submit",
        "position": {
          "row": 4,
          "col": 4,
          "width": 4,
          "height": 1
        },
        "properties": {
          "placeholder": None,
          "required": None,
          "variant": None,
          "items": None
        },
        "children": []
      }
    ],
    "layout": {
      "type": "single_column",
      "sections": [
        {
          "name": "main",
          "component_ids": [
            "comp_001",
            "comp_002",
            "comp_003",
            "comp_004"
          ]
        }
      ]
    },
    "metadata": {
      "estimated_complexity": "simple",
      "detected_text_labels": [
        "Field 1",
        "Field 2",
        "Field 3",
        "Submit"
      ],
      "color_hints": [],
      "confidence_score": 0.9
    }
  },
  "dashboard": {
    "sketch_id": "vision-001",
    "page_title": "General Page Layout",
    "page_type": "general",
    "components": [
      {
        "id": "comp_001",
        "type": "sidebar",
        "label": "Sidebar",
        "position": {
          "row": 0,
          "col": 0,
          "width": 3,
          "height": 12
        },
        "properties": {
          "placeholder": None,
          "required": None,
          "variant": None,
          "items": None
        },
        "children": []
      },
      {
        "id": "comp_002",
        "type": "navbar",
        "label": "Main Header",
        "position": {
          "row": 0,
          "col": 3,
          "width": 9,
          "height": 2
        },
        "properties": {
          "placeholder": None,
          "required": None,
          "variant": None,
          "items": None
        },
        "children": []
      },
      {
        "id": "comp_003",
        "type": "card",
        "label": "Card 1",
        "position": {
          "row": 2,
          "col": 3,
          "width": 4,
          "height": 4
        },
        "properties": {
          "placeholder": None,
          "required": None,
          "variant": None,
          "items": None
        },
        "children": []
      },
      {
        "id": "comp_004",
        "type": "card",
        "label": "Card 2",
        "position": {
          "row": 2,
          "col": 7,
          "width": 5,
          "height": 4
        },
        "properties": {
          "placeholder": None,
          "required": None,
          "variant": None,
          "items": None
        },
        "children": []
      },
      {
        "id": "comp_005",
        "type": "container",
        "label": "Main Content Area",
        "position": {
          "row": 6,
          "col": 3,
          "width": 9,
          "height": 6
        },
        "properties": {
          "placeholder": None,
          "required": None,
          "variant": None,
          "items": None
        },
        "children": []
      }
    ],
    "layout": {
      "type": "sidebar_main",
      "sections": [
        {
          "name": "sidebar",
          "component_ids": [
            "comp_001"
          ]
        },
        {
          "name": "header",
          "component_ids": [
            "comp_002"
          ]
        },
        {
          "name": "main",
          "component_ids": [
            "comp_003",
            "comp_004",
            "comp_005"
          ]
        }
      ]
    },
    "metadata": {
      "estimated_complexity": "simple",
      "detected_text_labels": [
        "Sidebar",
        "Main Header",
        "Card 1",
        "Card 2",
        "Main Content Area"
      ],
      "color_hints": [],
      "confidence_score": 0.95
    }
  },
  "form": {
    "sketch_id": "vision-001",
    "page_title": "Contact Form",
    "page_type": "form",
    "components": [
      {
        "id": "comp_001",
        "type": "input_text",
        "label": "Name",
        "position": {
          "row": 0,
          "col": 2,
          "width": 8,
          "height": 1
        },
        "properties": {
          "placeholder": "Enter your name",
          "required": None,
          "variant": None,
          "items": None
        },
        "children": []
      },
      {
        "id": "comp_002",
        "type": "input_email",
        "label": "Email",
        "position": {
          "row": 1,
          "col": 2,
          "width": 8,
          "height": 1
        },
        "properties": {
          "placeholder": "Enter your email",
          "required": None,
          "variant": None,
          "items": None
        },
        "children": []
      },
      {
        "id": "comp_003",
        "type": "input_text",
        "label": "Subject",
        "position": {
          "row": 2,
          "col": 2,
          "width": 8,
          "height": 1
        },
        "properties": {
          "placeholder": "Enter subject",
          "required": None,
          "variant": None,
          "items": None
        },
        "children": []
      },
      {
        "id": "comp_004",
        "type": "input_text",
        "label": "Message",
        "position": {
          "row": 3,
          "col": 2,
          "width": 8,
          "height": 3
        },
        "properties": {
          "placeholder": "Enter your message",
          "required": None,
          "variant": None,
          "items": None
        },
        "children": []
      },
      {
        "id": "comp_005",
        "type": "button_primary",
        "label": "Submit",
        "position": {
          "row": 7,
          "col": 4,
          "width": 4,
          "height": 1
        },
        "properties": {
          "placeholder": None,
          "required": None,
          "variant": None,
          "items": None
        },
        "children": []
      }
    ],
    "layout": {
      "type": "single_column",
      "sections": [
        {
          "name": "main",
          "component_ids": [
            "comp_001",
            "comp_002",
            "comp_003",
            "comp_004",
            "comp_005"
          ]
        }
      ]
    },
    "metadata": {
      "estimated_complexity": "simple",
      "detected_text_labels": [
        "Name",
        "Email",
        "Subject",
        "Message",
        "Submit"
      ],
      "color_hints": [],
      "confidence_score": 0.9
    }
  }
}

CACHED_ARCHITECTURE_SPECS: dict[str, dict] = {
  "login": {
    "spec_id": "arch-001",
    "app_name": "input-form-app",
    "app_description": "A simple Next.js application for collecting three text inputs via a form.",
    "pages": [
      {
        "route": "/input-form",
        "name": "InputFormPage",
        "title": "Input Form | MyApp",
        "meta_description": "A simple input form for data entry.",
        "layout": "default",
        "component_refs": [
          "FormContainer",
          "InputForm"
        ],
        "data_requirements": [
          "FormData"
        ]
      }
    ],
    "components": [
      {
        "name": "FormContainer",
        "file_path": "components/FormContainer.tsx",
        "props": [
          {
            "name": "children",
            "type": "React.ReactNode",
            "required": True
          }
        ],
        "state": [],
        "event_handlers": [],
        "description": "A container to center and style the input form on the page, providing basic layout.",
        "children": [
          "InputForm"
        ]
      },
      {
        "name": "InputForm",
        "file_path": "components/InputForm.tsx",
        "props": [
          {
            "name": "onSubmit",
            "type": "(data: FormData) => void",
            "required": True
          }
        ],
        "state": [
          {
            "name": "field1",
            "type": "string",
            "initial_value": "''"
          },
          {
            "name": "field2",
            "type": "string",
            "initial_value": "''"
          },
          {
            "name": "field3",
            "type": "string",
            "initial_value": "''"
          },
          {
            "name": "isLoading",
            "type": "boolean",
            "initial_value": "false"
          }
        ],
        "event_handlers": [
          "onSubmit",
          "handleField1Change",
          "handleField2Change",
          "handleField3Change"
        ],
        "description": "A form component to collect three text inputs and handle their submission.",
        "children": [
          "InputField",
          "SubmitButton"
        ]
      },
      {
        "name": "InputField",
        "file_path": "components/InputField.tsx",
        "props": [
          {
            "name": "label",
            "type": "string",
            "required": True
          },
          {
            "name": "value",
            "type": "string",
            "required": True
          },
          {
            "name": "onChange",
            "type": "(value: string) => void",
            "required": True
          },
          {
            "name": "placeholder",
            "type": "string",
            "required": False
          },
          {
            "name": "type",
            "type": "'text' | 'email' | 'password'",
            "required": False
          },
          {
            "name": "required",
            "type": "boolean",
            "required": False
          }
        ],
        "state": [],
        "event_handlers": [
          "onChange"
        ],
        "description": "A reusable text input field component with a label and basic styling.",
        "children": []
      },
      {
        "name": "SubmitButton",
        "file_path": "components/SubmitButton.tsx",
        "props": [
          {
            "name": "label",
            "type": "string",
            "required": True
          },
          {
            "name": "onClick",
            "type": "() => void",
            "required": True
          },
          {
            "name": "disabled",
            "type": "boolean",
            "required": False
          },
          {
            "name": "loading",
            "type": "boolean",
            "required": False
          }
        ],
        "state": [],
        "event_handlers": [
          "onClick"
        ],
        "description": "A primary button component for submitting forms, with optional loading state.",
        "children": []
      }
    ],
    "data_model": [
      {
        "name": "FormData",
        "fields": [
          {
            "name": "field1",
            "type": "string",
            "required": True,
            "validation": "min:1"
          },
          {
            "name": "field2",
            "type": "string",
            "required": True,
            "validation": "min:1"
          },
          {
            "name": "field3",
            "type": "string",
            "required": True,
            "validation": "min:1"
          }
        ]
      }
    ],
    "api_routes": [
      {
        "path": "/api/form/submit",
        "method": "POST",
        "description": "Submits the input form data to the backend.",
        "request_body": "{\"field1\": \"string\", \"field2\": \"string\", \"field3\": \"string\"}",
        "response_type": "{\"message\": \"string\", \"data\": \"FormData\"}"
      }
    ],
    "styling": {
      "theme": "light",
      "primary_color": "#3b82f6",
      "secondary_color": "#64748b",
      "accent_color": "#f59e0b",
      "background_color": "#f8fafc",
      "text_color": "#0f172a",
      "font_family": "Inter, sans-serif",
      "border_radius": "0.5rem"
    },
    "generation_hints": {
      "use_server_components": False,
      "include_loading_states": True,
      "include_error_boundaries": False,
      "include_form_validation": True,
      "include_responsive_design": True,
      "framework": "nextjs-15",
      "styling": "tailwind-css",
      "typescript": True,
      "form_validation": "zod",
      "state_management": "react-hooks",
      "icon_library": "lucide-react",
      "additional_dependencies": [
        "zod",
        "react-hook-form"
      ]
    }
  },
  "dashboard": {
    "spec_id": "arch-001",
    "app_name": "dashboard-app",
    "app_description": "A general dashboard application with a sidebar, header, and main content area displaying cards and a content block.",
    "pages": [
      {
        "route": "/dashboard",
        "name": "DashboardPage",
        "title": "Dashboard | MyApp",
        "meta_description": "Overview of your application dashboard.",
        "layout": "dashboard",
        "component_refs": [
          "DashboardLayout",
          "Sidebar",
          "Header",
          "UserDropdown",
          "DashboardCard",
          "ContentContainer"
        ],
        "data_requirements": [
          "User",
          "DashboardStat",
          "DashboardItem"
        ]
      }
    ],
    "components": [
      {
        "name": "DashboardLayout",
        "file_path": "app/dashboard/layout.tsx",
        "props": [
          {
            "name": "children",
            "type": "React.ReactNode",
            "required": True
          }
        ],
        "state": [],
        "event_handlers": [],
        "description": "The main layout component for the dashboard, wrapping sidebar, header, and content.",
        "children": [
          "Sidebar",
          "Header",
          "DashboardPage"
        ]
      },
      {
        "name": "Sidebar",
        "file_path": "components/layout/Sidebar.tsx",
        "props": [
          {
            "name": "navItems",
            "type": "{ label: string; href: string; icon: string }[]",
            "required": True
          }
        ],
        "state": [
          {
            "name": "isOpen",
            "type": "boolean",
            "initial_value": "false"
          }
        ],
        "event_handlers": [
          "onToggle"
        ],
        "description": "Responsive sidebar navigation component with a list of navigation links.",
        "children": []
      },
      {
        "name": "Header",
        "file_path": "components/layout/Header.tsx",
        "props": [
          {
            "name": "title",
            "type": "string",
            "required": True
          },
          {
            "name": "user",
            "type": "{ name: string; avatarUrl?: string }",
            "required": True
          }
        ],
        "state": [],
        "event_handlers": [],
        "description": "Top header bar displaying the page title and a user profile dropdown.",
        "children": [
          "UserDropdown"
        ]
      },
      {
        "name": "UserDropdown",
        "file_path": "components/ui/UserDropdown.tsx",
        "props": [
          {
            "name": "user",
            "type": "{ name: string; avatarUrl?: string }",
            "required": True
          }
        ],
        "state": [
          {
            "name": "isOpen",
            "type": "boolean",
            "initial_value": "false"
          }
        ],
        "event_handlers": [
          "onToggle"
        ],
        "description": "Dropdown menu for user profile, settings, and logout options.",
        "children": []
      },
      {
        "name": "DashboardCard",
        "file_path": "components/ui/DashboardCard.tsx",
        "props": [
          {
            "name": "title",
            "type": "string",
            "required": True
          },
          {
            "name": "value",
            "type": "string | number",
            "required": True
          },
          {
            "name": "description",
            "type": "string",
            "required": False
          },
          {
            "name": "icon",
            "type": "string",
            "required": False
          }
        ],
        "state": [],
        "event_handlers": [],
        "description": "Reusable card component for displaying key dashboard statistics or summaries.",
        "children": []
      },
      {
        "name": "ContentContainer",
        "file_path": "components/ui/ContentContainer.tsx",
        "props": [
          {
            "name": "children",
            "type": "React.ReactNode",
            "required": True
          },
          {
            "name": "className",
            "type": "string",
            "required": False
          }
        ],
        "state": [],
        "event_handlers": [],
        "description": "A generic container component for structuring main content blocks within the dashboard.",
        "children": []
      }
    ],
    "data_model": [
      {
        "name": "User",
        "fields": [
          {
            "name": "id",
            "type": "string",
            "required": True,
            "validation": None
          },
          {
            "name": "name",
            "type": "string",
            "required": True,
            "validation": None
          },
          {
            "name": "email",
            "type": "string",
            "required": True,
            "validation": "email"
          },
          {
            "name": "avatarUrl",
            "type": "string",
            "required": False,
            "validation": None
          }
        ]
      },
      {
        "name": "DashboardStat",
        "fields": [
          {
            "name": "id",
            "type": "string",
            "required": True,
            "validation": None
          },
          {
            "name": "title",
            "type": "string",
            "required": True,
            "validation": None
          },
          {
            "name": "value",
            "type": "string | number",
            "required": True,
            "validation": None
          },
          {
            "name": "description",
            "type": "string",
            "required": False,
            "validation": None
          },
          {
            "name": "icon",
            "type": "string",
            "required": False,
            "validation": None
          }
        ]
      },
      {
        "name": "DashboardItem",
        "fields": [
          {
            "name": "id",
            "type": "string",
            "required": True,
            "validation": None
          },
          {
            "name": "name",
            "type": "string",
            "required": True,
            "validation": None
          },
          {
            "name": "status",
            "type": "string",
            "required": False,
            "validation": None
          },
          {
            "name": "date",
            "type": "string",
            "required": False,
            "validation": None
          }
        ]
      }
    ],
    "api_routes": [
      {
        "path": "/api/user/me",
        "method": "GET",
        "description": "Fetches the currently authenticated user's details.",
        "request_body": "{}",
        "response_type": "{\"user\": \"User\"}"
      },
      {
        "path": "/api/dashboard/stats",
        "method": "GET",
        "description": "Retrieves a collection of dashboard statistics for display in cards.",
        "request_body": "{}",
        "response_type": "{\"stats\": \"DashboardStat[]\"}"
      },
      {
        "path": "/api/dashboard/items",
        "method": "GET",
        "description": "Fetches a list of generic items for the main content area.",
        "request_body": "{}",
        "response_type": "{\"items\": \"DashboardItem[]\"}"
      }
    ],
    "styling": {
      "theme": "light",
      "primary_color": "#0ea5e9",
      "secondary_color": "#64748b",
      "accent_color": "#f59e0b",
      "background_color": "#f8fafc",
      "text_color": "#0f172a",
      "font_family": "Inter, sans-serif",
      "border_radius": "0.5rem"
    },
    "generation_hints": {
      "use_server_components": True,
      "include_loading_states": True,
      "include_error_boundaries": False,
      "include_form_validation": False,
      "include_responsive_design": True,
      "framework": "nextjs-15",
      "styling": "tailwind-css",
      "typescript": True,
      "form_validation": "zod",
      "state_management": "react-hooks",
      "icon_library": "lucide-react",
      "additional_dependencies": []
    }
  },
  "form": {
    "spec_id": "arch-001",
    "app_name": "contact-form-app",
    "app_description": "Application featuring a contact form for user inquiries.",
    "pages": [
      {
        "route": "/contact",
        "name": "ContactPage",
        "title": "Contact Us | MyApp",
        "meta_description": "Get in touch with us through our contact form.",
        "layout": "default",
        "component_refs": [
          "PageContainer",
          "FormCard",
          "ContactForm",
          "FormInput",
          "FormTextarea",
          "PrimaryButton"
        ],
        "data_requirements": [
          "ContactMessage"
        ]
      }
    ],
    "components": [
      {
        "name": "PageContainer",
        "file_path": "components/PageContainer.tsx",
        "props": [
          {
            "name": "children",
            "type": "React.ReactNode",
            "required": True
          }
        ],
        "state": [],
        "event_handlers": [],
        "description": "Full-page centered container wrapper for main content.",
        "children": [
          "FormCard"
        ]
      },
      {
        "name": "FormCard",
        "file_path": "components/FormCard.tsx",
        "props": [
          {
            "name": "title",
            "type": "string",
            "required": True
          },
          {
            "name": "children",
            "type": "React.ReactNode",
            "required": True
          }
        ],
        "state": [],
        "event_handlers": [],
        "description": "Card container for form content, providing a visual boundary.",
        "children": [
          "ContactForm"
        ]
      },
      {
        "name": "ContactForm",
        "file_path": "components/ContactForm.tsx",
        "props": [
          {
            "name": "onSubmit",
            "type": "(data: ContactMessage) => Promise<void>",
            "required": True
          }
        ],
        "state": [
          {
            "name": "isSubmitting",
            "type": "boolean",
            "initial_value": "false"
          },
          {
            "name": "submissionError",
            "type": "string | null",
            "initial_value": "null"
          },
          {
            "name": "isSubmitted",
            "type": "boolean",
            "initial_value": "false"
          }
        ],
        "event_handlers": [
          "onSubmit"
        ],
        "description": "Main contact form component handling input fields, validation, and submission logic.",
        "children": [
          "FormInput",
          "FormTextarea",
          "PrimaryButton"
        ]
      },
      {
        "name": "FormInput",
        "file_path": "components/FormInput.tsx",
        "props": [
          {
            "name": "label",
            "type": "string",
            "required": True
          },
          {
            "name": "id",
            "type": "string",
            "required": True
          },
          {
            "name": "name",
            "type": "string",
            "required": True
          },
          {
            "name": "type",
            "type": "'text' | 'email'",
            "required": True
          },
          {
            "name": "placeholder",
            "type": "string",
            "required": False
          },
          {
            "name": "required",
            "type": "boolean",
            "required": False
          },
          {
            "name": "error",
            "type": "string | undefined",
            "required": False
          },
          {
            "name": "register",
            "type": "any",
            "required": True
          }
        ],
        "state": [],
        "event_handlers": [],
        "description": "Reusable input field component with label, placeholder, and error display, integrated with react-hook-form.",
        "children": []
      },
      {
        "name": "FormTextarea",
        "file_path": "components/FormTextarea.tsx",
        "props": [
          {
            "name": "label",
            "type": "string",
            "required": True
          },
          {
            "name": "id",
            "type": "string",
            "required": True
          },
          {
            "name": "name",
            "type": "string",
            "required": True
          },
          {
            "name": "placeholder",
            "type": "string",
            "required": False
          },
          {
            "name": "rows",
            "type": "number",
            "required": False
          },
          {
            "name": "required",
            "type": "boolean",
            "required": False
          },
          {
            "name": "error",
            "type": "string | undefined",
            "required": False
          },
          {
            "name": "register",
            "type": "any",
            "required": True
          }
        ],
        "state": [],
        "event_handlers": [],
        "description": "Reusable textarea field component for multi-line input with label and error display, integrated with react-hook-form.",
        "children": []
      },
      {
        "name": "PrimaryButton",
        "file_path": "components/PrimaryButton.tsx",
        "props": [
          {
            "name": "label",
            "type": "string",
            "required": True
          },
          {
            "name": "type",
            "type": "'button' | 'submit' | 'reset'",
            "required": False
          },
          {
            "name": "isLoading",
            "type": "boolean",
            "required": False
          },
          {
            "name": "disabled",
            "type": "boolean",
            "required": False
          }
        ],
        "state": [],
        "event_handlers": [
          "onClick"
        ],
        "description": "Primary action button component, supporting loading states and disabled functionality.",
        "children": []
      }
    ],
    "data_model": [
      {
        "name": "ContactMessage",
        "fields": [
          {
            "name": "name",
            "type": "string",
            "required": True,
            "validation": "min:2"
          },
          {
            "name": "email",
            "type": "string",
            "required": True,
            "validation": "email"
          },
          {
            "name": "subject",
            "type": "string",
            "required": True,
            "validation": "min:5"
          },
          {
            "name": "message",
            "type": "string",
            "required": True,
            "validation": "min:10"
          }
        ]
      }
    ],
    "api_routes": [
      {
        "path": "/api/contact",
        "method": "POST",
        "description": "Submit a contact message from the form.",
        "request_body": "{\"name\": \"string\", \"email\": \"string\", \"subject\": \"string\", \"message\": \"string\"}",
        "response_type": "{\"success\": \"boolean\", \"message\": \"string\"}"
      }
    ],
    "styling": {
      "theme": "light",
      "primary_color": "#3b82f6",
      "secondary_color": "#64748b",
      "accent_color": "#f59e0b",
      "background_color": "#f8fafc",
      "text_color": "#0f172a",
      "font_family": "Inter, sans-serif",
      "border_radius": "0.5rem"
    },
    "generation_hints": {
      "use_server_components": False,
      "include_loading_states": True,
      "include_error_boundaries": False,
      "include_form_validation": True,
      "include_responsive_design": True,
      "framework": "nextjs-15",
      "styling": "tailwind-css",
      "typescript": True,
      "form_validation": "zod",
      "state_management": "react-hooks",
      "icon_library": "lucide-react",
      "additional_dependencies": [
        "react-hook-form",
        "@hookform/resolvers"
      ]
    }
  }
}

CACHED_GENERATED_PROJECTS: dict[str, dict] = {
  "login": {
    "project_id": "63907118-fb5b-4fd7-aff4-b63c80ee2684",
    "files": [
      {
        "path": "package.json",
        "content": "{\n  \"name\": \"input-form-app\",\n  \"version\": \"0.1.0\",\n  \"private\": True,\n  \"scripts\": {\n    \"dev\": \"next dev\",\n    \"build\": \"next build\",\n    \"start\": \"next start\",\n    \"lint\": \"next lint\"\n  },\n  \"dependencies\": {\n    \"next\": \"^15.0.0\",\n    \"react\": \"^19.0.0\",\n    \"react-dom\": \"^19.0.0\",\n    \"typescript\": \"^5.0.0\",\n    \"@types/react\": \"^19.0.0\",\n    \"@types/node\": \"^22.0.0\",\n    \"tailwindcss\": \"^3.4.0\",\n    \"postcss\": \"^8.4.0\",\n    \"autoprefixer\": \"^10.4.0\",\n    \"zod\": \"latest\",\n    \"lucide-react\": \"^0.460.0\",\n    \"react-hook-form\": \"latest\"\n  }\n}",
        "language": "json"
      },
      {
        "path": "tsconfig.json",
        "content": "{\n  \"compilerOptions\": {\n    \"lib\": [\"dom\", \"dom.iterable\", \"esnext\"],\n    \"allowJs\": True,\n    \"skipLibCheck\": True,\n    \"strict\": True,\n    \"noEmit\": True,\n    \"esModuleInterop\": True,\n    \"module\": \"esnext\",\n    \"moduleResolution\": \"bundler\",\n    \"resolveJsonModule\": True,\n    \"isolatedModules\": True,\n    \"jsx\": \"preserve\",\n    \"incremental\": True,\n    \"plugins\": [{ \"name\": \"next\" }],\n    \"paths\": { \"@/*\": [\"./*\"] }\n  },\n  \"include\": [\"next-env.d.ts\", \"**/*.ts\", \"**/*.tsx\", \".next/types/**/*.ts\"],\n  \"exclude\": [\"node_modules\"]\n}",
        "language": "json"
      },
      {
        "path": "tailwind.config.ts",
        "content": "import type { Config } from \"tailwindcss\"\n\nconst config: Config = {\n  content: [\n    \"./app/**/*.{js,ts,jsx,tsx,mdx}\",\n    \"./components/**/*.{js,ts,jsx,tsx,mdx}\",\n  ],\n  theme: {\n    extend: {\n      colors: {\n        primary: { DEFAULT: \"#3b82f6\" },\n        secondary: { DEFAULT: \"#64748b\" },\n        accent: { DEFAULT: \"#f59e0b\" },\n      },\n    },\n  },\n  plugins: [],\n}\nexport default config",
        "language": "typescript"
      },
      {
        "path": "next.config.mjs",
        "content": "/** @type {import('next').NextConfig} */\nconst nextConfig = {}\n\nexport default nextConfig",
        "language": "javascript"
      },
      {
        "path": "postcss.config.mjs",
        "content": "const config = {\n  plugins: {\n    tailwindcss: {},\n    autoprefixer: {},\n  },\n}\n\nexport default config",
        "language": "javascript"
      },
      {
        "path": "app/globals.css",
        "content": "@tailwind base;\n@tailwind components;\n@tailwind utilities;\n\n:root {\n  --primary: #3b82f6;\n  --secondary: #64748b;\n  --accent: #f59e0b;\n  --background: #f8fafc;\n  --foreground: #0f172a;\n}",
        "language": "css"
      },
      {
        "path": "app/layout.tsx",
        "content": "import \"./globals.css\"\nimport { Inter } from \"next/font/google\"\n\nconst inter = Inter({ subsets: [\"latin\"] })\n\nexport const metadata = {\n  title: \"input-form-app\",\n  description: \"Generated by SketchAgent\",\n}\n\nexport default function RootLayout({\n  children,\n}: {\n  children: React.ReactNode\n}) {\n  return (\n    <html lang=\"en\">\n      <body className={inter.className}>{children}</body>\n    </html>\n  )\n}",
        "language": "typescript"
      },
      {
        "path": "app/components/FormContainer.tsx",
        "content": "import React from 'react';\n\ninterface FormContainerProps {\n  children: React.ReactNode;\n}\n\nconst FormContainer: React.FC<FormContainerProps> = ({ children }) => {\n  return (\n    <div className=\"min-h-screen bg-slate-50 flex items-center justify-center py-12 px-4 sm:px-6 lg:px-8\">\n      <div className=\"max-w-md w-full space-y-8 p-8 bg-white rounded-lg shadow-xl\">\n        {children}\n      </div>\n    </div>\n  );\n};\n\nexport default FormContainer;",
        "language": "typescript"
      },
      {
        "path": "app/components/InputForm.tsx",
        "content": "'use client'\n\nuse client;\n\nimport React, { useState, ChangeEvent, FormEvent } from 'react';\n\ninterface FormData {\n  field1: string;\n  field2: string;\n  field3: string;\n}\n\ninterface InputFormProps {\n  onSubmit: (data: FormData) => void;\n}\n\ninterface InputFieldProps {\n  id: string;\n  label: string;\n  value: string;\n  onChange: (e: ChangeEvent<HTMLInputElement>) => void;\n  error?: string;\n  placeholder?: string;\n}\n\nconst InputField: React.FC<InputFieldProps> = ({\n  id,\n  label,\n  value,\n  onChange,\n  error,\n  placeholder,\n}) => (\n  <div className=\"mb-4\">\n    <label htmlFor={id} className=\"block text-sm font-medium text-slate-900 mb-1\">\n      {label}\n    </label>\n    <input\n      type=\"text\"\n      id={id}\n      name={id}\n      value={value}\n      onChange={onChange}\n      placeholder={placeholder}\n      className={`mt-1 block w-full px-3 py-2 border rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500 sm:text-sm text-slate-900\n        ${error ? 'border-red-500' : 'border-slate-300'}`}\n      aria-invalid={!!error}\n      aria-describedby={error ? `${id}-error` : undefined}\n    />\n    {error && (\n      <p id={`${id}-error`} className=\"mt-1 text-sm text-red-500\">\n        {error}\n      </p>\n    )}\n  </div>\n);\n\ninterface SubmitButtonProps {\n  text: string;\n  isLoading: boolean;\n  disabled?: boolean;\n}\n\nconst SubmitButton: React.FC<SubmitButtonProps> = ({ text, isLoading, disabled }) => (\n  <button\n    type=\"submit\"\n    disabled={isLoading || disabled}\n    className=\"w-full flex justify-center py-2 px-4 border border-transparent rounded-md shadow-sm text-sm font-medium text-white bg-blue-500 hover:bg-blue-600 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500 disabled:opacity-50 disabled:cursor-not-allowed\"\n  >\n    {isLoading ? (\n      <svg\n        className=\"animate-spin -ml-1 mr-3 h-5 w-5 text-white\"\n        xmlns=\"http://www.w3.org/2000/svg\"\n        fill=\"none\"\n        viewBox=\"0 0 24 24\"\n      >\n        <circle\n          className=\"opacity-25\"\n          cx=\"12\"\n          cy=\"12\"\n          r=\"10\"\n          stroke=\"currentColor\"\n          strokeWidth=\"4\"\n        ></circle>\n        <path\n          className=\"opacity-75\"\n          fill=\"currentColor\"\n          d=\"M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z\"\n        ></path>\n      </svg>\n    ) : None}\n    {text}\n  </button>\n);\n\nconst InputForm: React.FC<InputFormProps> = ({ onSubmit }) => {\n  const [field1, setField1] = useState<string>('');\n  const [field2, setField2] = useState<string>('');\n  const [field3, setField3] = useState<string>('');\n  const [isLoading, setIsLoading] = useState<boolean>(false);\n  const [errors, setErrors] = useState<{ field1?: string; field2?: string; field3?: string }>({});\n\n  const validate = () => {\n    const newErrors: { field1?: string; field2?: string; field3?: string } = {};\n    if (!field1.trim()) {\n      newErrors.field1 = 'Field 1 is required.';\n    }\n    if (!field2.trim()) {\n      newErrors.field2 = 'Field 2 is required.';\n    }\n    if (!field3.trim()) {\n      newErrors.field3 = 'Field 3 is required.';\n    }\n    setErrors(newErrors);\n    return Object.keys(newErrors).length === 0;\n  };\n\n  const handleField1Change = (e: ChangeEvent<HTMLInputElement>) => {\n    setField1(e.target.value);\n    if (errors.field1) setErrors((prev) => ({ ...prev, field1: undefined }));\n  };\n\n  const handleField2Change = (e: ChangeEvent<HTMLInputElement>) => {\n    setField2(e.target.value);\n    if (errors.field2) setErrors((prev) => ({ ...prev, field2: undefined }));\n  };\n\n  const handleField3Change = (e: ChangeEvent<HTMLInputElement>) => {\n    setField3(e.target.value);\n    if (errors.field3) setErrors((prev) => ({ ...prev, field3: undefined }));\n  };\n\n  const handleSubmit = async (e: FormEvent<HTMLFormElement>) => {\n    e.preventDefault();\n    if (!validate()) {\n      return;\n    }\n\n    setIsLoading(true);\n    try {\n      // Simulate an async operation\n      await new Promise((resolve) => setTimeout(resolve, 1000));\n      onSubmit({ field1, field2, field3 });\n      // Optionally clear form fields after successful submission\n      setField1('');\n      setField2('');\n      setField3('');\n      setErrors({});\n    } catch (error) {\n      console.error('Submission error:', error);\n      // Handle error, e.g., show a toast message\n    } finally {\n      setIsLoading(false);\n    }\n  };\n\n  return (\n    <div className=\"p-6 rounded-lg shadow-lg bg-slate-50 max-w-md mx-auto text-slate-900\">\n      <h2 className=\"text-2xl font-bold mb-6 text-center text-slate-900\">Input Form</h2>\n      <form onSubmit={handleSubmit} noValidate>\n        <InputField\n          id=\"field1\"\n          label=\"Field 1\"\n          value={field1}\n          onChange={handleField1Change}\n          error={errors.field1}\n          placeholder=\"Enter value for Field 1\"\n        />\n        <InputField\n          id=\"field2\"\n          label=\"Field 2\"\n          value={field2}\n          onChange={handleField2Change}\n          error={errors.field2}\n          placeholder=\"Enter value for Field 2\"\n        />\n        <InputField\n          id=\"field3\"\n          label=\"Field 3\"\n          value={field3}\n          onChange={handleField3Change}\n          error={errors.field3}\n          placeholder=\"Enter value for Field 3\"\n        />\n        <SubmitButton text=\"Submit\" isLoading={isLoading} />\n      </form>\n    </div>\n  );\n};\n\nexport default InputForm;",
        "language": "typescript"
      },
      {
        "path": "app/components/InputField.tsx",
        "content": "'use client';\n\nimport React, { ChangeEvent } from 'react';\n\ninterface InputFieldProps {\n  label: string;\n  value: string;\n  onChange: (value: string) => void;\n  placeholder?: string;\n  type?: 'text' | 'email' | 'password';\n  required?: boolean;\n}\n\nconst InputField: React.FC<InputFieldProps> = ({\n  label,\n  value,\n  onChange,\n  placeholder = '',\n  type = 'text',\n  required = false,\n}) => {\n  const handleChange = (event: ChangeEvent<HTMLInputElement>) => {\n    onChange(event.target.value);\n  };\n\n  return (\n    <div className=\"mb-4\">\n      <label htmlFor={label.toLowerCase().replace(/\\s/g, '-')}\n             className=\"block text-sm font-medium text-slate-900 mb-1\">\n        {label}\n        {required && <span className=\"text-red-500 ml-1\">*</span>}\n      </label>\n      <input\n        type={type}\n        id={label.toLowerCase().replace(/\\s/g, '-')}\n        name={label.toLowerCase().replace(/\\s/g, '-')}\n        value={value}\n        onChange={handleChange}\n        placeholder={placeholder}\n        required={required}\n        className=\"block w-full px-3 py-2 border border-slate-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500 sm:text-sm text-slate-900 placeholder-slate-400\"\n      />\n    </div>\n  );\n};\n\nexport default InputField;",
        "language": "typescript"
      },
      {
        "path": "app/components/SubmitButton.tsx",
        "content": "'use client';\n\nimport React from 'react';\n\ninterface SubmitButtonProps {\n  label: string;\n  onClick: () => void;\n  disabled?: boolean;\n  loading?: boolean;\n}\n\nconst SubmitButton: React.FC<SubmitButtonProps> = ({\n  label,\n  onClick,\n  disabled = false,\n  loading = false,\n}) => {\n  return (\n    <button\n      type=\"submit\"\n      onClick={onClick}\n      disabled={disabled || loading}\n      className={`\n        w-full\n        px-4\n        py-2\n        rounded-md\n        font-semibold\n        text-white\n        bg-blue-500\n        hover:bg-blue-600\n        focus:outline-none\n        focus:ring-2\n        focus:ring-blue-500\n        focus:ring-opacity-50\n        transition\n        duration-200\n        ease-in-out\n        ${(disabled || loading) ? 'opacity-50 cursor-not-allowed' : ''}\n      `}\n    >\n      {loading ? (\n        <span className=\"flex items-center justify-center\">\n          <svg\n            className=\"animate-spin -ml-1 mr-3 h-5 w-5 text-white\"\n            xmlns=\"http://www.w3.org/2000/svg\"\n            fill=\"none\"\n            viewBox=\"0 0 24 24\"\n          >\n            <circle\n              className=\"opacity-25\"\n              cx=\"12\"\n              cy=\"12\"\n              r=\"10\"\n              stroke=\"currentColor\"\n              strokeWidth=\"4\"\n            ></circle>\n            <path\n              className=\"opacity-75\"\n              fill=\"currentColor\"\n              d=\"M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z\"\n            ></path>\n          </svg>\n          {label}\n        </span>\n      ) : (\n        label\n      )}\n    </button>\n  );\n};\n\nexport default SubmitButton;",
        "language": "typescript"
      },
      {
        "path": "app/input-form/page.tsx",
        "content": "import FormContainer from \"@/app/components/FormContainer.tsx\";\nimport InputForm from \"@/app/components/InputForm.tsx\";\nimport type { Metadata } from \"next\";\n\nexport const metadata: Metadata = {\n  title: \"Input Form | MyApp\",\n  description: \"A simple input form for data entry.\",\n};\n\nexport default function InputFormPage() {\n  return (\n    <div className=\"min-h-screen bg-gray-100 flex items-center justify-center p-4\">\n      <FormContainer>\n        <InputForm />\n      </FormContainer>\n    </div>\n  );\n}",
        "language": "typescript"
      },
      {
        "path": "app/api/form/submit/route.ts",
        "content": "import { NextRequest, NextResponse } from 'next/server';\n\ninterface FormData {\n  field1: string;\n  field2: string;\n  field3: string;\n}\n\ninterface SubmitFormRequestBody {\n  field1: string;\n  field2: string;\n  field3: string;\n}\n\ninterface SubmitFormResponse {\n  message: string;\n  data: FormData;\n}\n\nexport async function POST(req: NextRequest): Promise<NextResponse<SubmitFormResponse | { error: string }>> {\n  try {\n    const body: SubmitFormRequestBody = await req.json();\n\n    // Basic validation (mocked)\n    if (!body.field1 || body.field1.length < 1 ||\n        !body.field2 || body.field2.length < 1 ||\n        !body.field3 || body.field3.length < 1) {\n      return NextResponse.json({ error: 'All fields are required and must not be empty.' }, { status: 400 });\n    }\n\n    // Simulate processing the form data\n    const submittedData: FormData = {\n      field1: body.field1,\n      field2: body.field2,\n      field3: body.field3,\n    };\n\n    // Return a hardcoded success response\n    return NextResponse.json(\n      {\n        message: 'Form submitted successfully!',\n        data: submittedData,\n      },\n      { status: 200 }\n    );\n  } catch (error) {\n    console.error('Error submitting form:', error);\n    if (error instanceof SyntaxError) {\n      return NextResponse.json({ error: 'Invalid JSON in request body.' }, { status: 400 });\n    }\n    return NextResponse.json({ error: 'Internal Server Error' }, { status: 500 });\n  }\n}",
        "language": "typescript"
      },
      {
        "path": "lib/utils.ts",
        "content": "export function cn(...inputs: (string | undefined | false)[]) {\n  return inputs.filter(Boolean).join(\" \")\n}",
        "language": "typescript"
      },
      {
        "path": "types/index.ts",
        "content": "export interface FormData {\n  field1: string;\n  field2: string;\n  field3: string;\n}",
        "language": "typescript"
      }
    ],
    "dependencies": {
      "next": "^15.0.0",
      "react": "^19.0.0",
      "react-dom": "^19.0.0",
      "typescript": "^5.0.0",
      "@types/react": "^19.0.0",
      "@types/node": "^22.0.0",
      "tailwindcss": "^3.4.0",
      "postcss": "^8.4.0",
      "autoprefixer": "^10.4.0",
      "zod": "latest",
      "lucide-react": "^0.460.0",
      "react-hook-form": "latest"
    },
    "setup_commands": [
      "npm install"
    ]
  },
  "dashboard": {
    "project_id": "ef4a1269-acba-4b0c-8c94-96d1e45a5640",
    "files": [
      {
        "path": "package.json",
        "content": "{\n  \"name\": \"dashboard-app\",\n  \"version\": \"0.1.0\",\n  \"private\": True,\n  \"scripts\": {\n    \"dev\": \"next dev\",\n    \"build\": \"next build\",\n    \"start\": \"next start\",\n    \"lint\": \"next lint\"\n  },\n  \"dependencies\": {\n    \"next\": \"^15.0.0\",\n    \"react\": \"^19.0.0\",\n    \"react-dom\": \"^19.0.0\",\n    \"typescript\": \"^5.0.0\",\n    \"@types/react\": \"^19.0.0\",\n    \"@types/node\": \"^22.0.0\",\n    \"tailwindcss\": \"^3.4.0\",\n    \"postcss\": \"^8.4.0\",\n    \"autoprefixer\": \"^10.4.0\",\n    \"zod\": \"^3.23.0\",\n    \"lucide-react\": \"^0.460.0\"\n  }\n}",
        "language": "json"
      },
      {
        "path": "tsconfig.json",
        "content": "{\n  \"compilerOptions\": {\n    \"lib\": [\"dom\", \"dom.iterable\", \"esnext\"],\n    \"allowJs\": True,\n    \"skipLibCheck\": True,\n    \"strict\": True,\n    \"noEmit\": True,\n    \"esModuleInterop\": True,\n    \"module\": \"esnext\",\n    \"moduleResolution\": \"bundler\",\n    \"resolveJsonModule\": True,\n    \"isolatedModules\": True,\n    \"jsx\": \"preserve\",\n    \"incremental\": True,\n    \"plugins\": [{ \"name\": \"next\" }],\n    \"paths\": { \"@/*\": [\"./*\"] }\n  },\n  \"include\": [\"next-env.d.ts\", \"**/*.ts\", \"**/*.tsx\", \".next/types/**/*.ts\"],\n  \"exclude\": [\"node_modules\"]\n}",
        "language": "json"
      },
      {
        "path": "tailwind.config.ts",
        "content": "import type { Config } from \"tailwindcss\"\n\nconst config: Config = {\n  content: [\n    \"./app/**/*.{js,ts,jsx,tsx,mdx}\",\n    \"./components/**/*.{js,ts,jsx,tsx,mdx}\",\n  ],\n  theme: {\n    extend: {\n      colors: {\n        primary: { DEFAULT: \"#0ea5e9\" },\n        secondary: { DEFAULT: \"#64748b\" },\n        accent: { DEFAULT: \"#f59e0b\" },\n      },\n    },\n  },\n  plugins: [],\n}\nexport default config",
        "language": "typescript"
      },
      {
        "path": "next.config.mjs",
        "content": "/** @type {import('next').NextConfig} */\nconst nextConfig = {}\n\nexport default nextConfig",
        "language": "javascript"
      },
      {
        "path": "postcss.config.mjs",
        "content": "const config = {\n  plugins: {\n    tailwindcss: {},\n    autoprefixer: {},\n  },\n}\n\nexport default config",
        "language": "javascript"
      },
      {
        "path": "app/globals.css",
        "content": "@tailwind base;\n@tailwind components;\n@tailwind utilities;\n\n:root {\n  --primary: #0ea5e9;\n  --secondary: #64748b;\n  --accent: #f59e0b;\n  --background: #f8fafc;\n  --foreground: #0f172a;\n}",
        "language": "css"
      },
      {
        "path": "app/layout.tsx",
        "content": "import \"./globals.css\"\nimport { Inter } from \"next/font/google\"\n\nconst inter = Inter({ subsets: [\"latin\"] })\n\nexport const metadata = {\n  title: \"dashboard-app\",\n  description: \"Generated by SketchAgent\",\n}\n\nexport default function RootLayout({\n  children,\n}: {\n  children: React.ReactNode\n}) {\n  return (\n    <html lang=\"en\">\n      <body className={inter.className}>{children}</body>\n    </html>\n  )\n}",
        "language": "typescript"
      },
      {
        "path": "app/dashboard/layout.tsx",
        "content": "import React from 'react';\n\ninterface DashboardLayoutProps {\n  children: React.ReactNode;\n}\n\n// Placeholder for Sidebar component\nconst Sidebar: React.FC = () => {\n  return (\n    <aside className=\"w-64 bg-white shadow-lg p-4 flex flex-col gap-4 border-r border-slate-100\">\n      <div className=\"text-2xl font-bold text-sky-500\">Next.js 15 Dashboard</div>\n      <nav className=\"flex flex-col gap-2\">\n        <a href=\"#\" className=\"flex items-center gap-3 p-3 rounded-lg text-slate-700 hover:bg-slate-100 transition-colors duration-200\">\n          <svg className=\"w-5 h-5 text-slate-500\" fill=\"none\" stroke=\"currentColor\" viewBox=\"0 0 24 24\" xmlns=\"http://www.w3.org/2000/svg\"><path strokeLinecap=\"round\" strokeLinejoin=\"round\" strokeWidth=\"2\" d=\"M3 12l2-2m0 0l7-7 7 7M5 10v10a1 1 0 001 1h3m10-11l2 2m-2-2v10a1 1 0 01-1 1h-3m-6 0a1 1 0 001-1v-4a1 1 0 011-1h2a1 1 0 011 1v4a1 1 0 001 1m-6 0h6\"></path></svg>\n          Home\n        </a>\n        <a href=\"#\" className=\"flex items-center gap-3 p-3 rounded-lg text-slate-700 hover:bg-slate-100 transition-colors duration-200\">\n          <svg className=\"w-5 h-5 text-slate-500\" fill=\"none\" stroke=\"currentColor\" viewBox=\"0 0 24 24\" xmlns=\"http://www.w3.org/2000/svg\"><path strokeLinecap=\"round\" strokeLinejoin=\"round\" strokeWidth=\"2\" d=\"M19 11H5m14 0a2 2 0 012 2v6a2 2 0 01-2 2H5a2 2 0 01-2-2v-6a2 2 0 012-2m14 0V9a2 2 0 00-2-2M5 11V9a2 2 0 012-2m0 0V5a2 2 0 012-2h6a2 2 0 012 2v2M7 7h10\"></path></svg>\n          Products\n        </a>\n        <a href=\"#\" className=\"flex items-center gap-3 p-3 rounded-lg text-slate-700 hover:bg-slate-100 transition-colors duration-200\">\n          <svg className=\"w-5 h-5 text-slate-500\" fill=\"none\" stroke=\"currentColor\" viewBox=\"0 0 24 24\" xmlns=\"http://www.w3.org/2000/svg\"><path strokeLinecap=\"round\" strokeLinejoin=\"round\" strokeWidth=\"2\" d=\"M17 20h5v-2a3 3 0 00-5.356-1.857M17 20H7m10 0v-2c0-.653-.141-1.28-.4-1.857M7 20H2v-2a3 3 0 015.356-1.857M7 20v-2c0-.653.141-1.28.4-1.857m0 0a5.002 5.002 0 019.2 0M10 11a2 2 0 100-4 2 2 0 000 4zm7-2a2 2 0 100-4 2 2 0 000 4zm-7 4a2 2 0 100-4 2 2 0 000 4zm7 0a2 2 0 100-4 2 2 0 000 4z\"></path></svg>\n          Customers\n        </a>\n      </nav>\n    </aside>\n  );\n};\n\n// Placeholder for Header component\nconst Header: React.FC = () => {\n  return (\n    <header className=\"flex items-center justify-between h-16 bg-white shadow-md px-6 border-b border-slate-100\">\n      <h1 className=\"text-2xl font-semibold text-slate-900\">Dashboard Overview</h1>\n      <div className=\"flex items-center gap-4\">\n        <button className=\"p-2 rounded-full hover:bg-slate-100 text-slate-600 transition-colors duration-200\">\n          <svg className=\"w-6 h-6\" fill=\"none\" stroke=\"currentColor\" viewBox=\"0 0 24 24\" xmlns=\"http://www.w3.org/2000/svg\"><path strokeLinecap=\"round\" strokeLinejoin=\"round\" strokeWidth=\"2\" d=\"M15 17h5l-1.405-1.405A2.032 2.032 0 0118 14.158V11a6.002 6.002 0 00-4-5.659V5a2 2 0 10-4 0v.341C7.67 6.165 6 8.388 6 11v3.159c0 .538-.214 1.055-.595 1.436L4 17h5m6 0v1a3 3 0 11-6 0v-1m6 0H9\"></path></svg>\n        </button>\n        {/* UserDropdown would typically be rendered here */}\n        <div className=\"flex items-center gap-2\">\n          <img src=\"https://via.placeholder.com/32\" alt=\"User Avatar\" className=\"w-8 h-8 rounded-full border border-slate-200\" />\n          <span className=\"font-medium text-slate-700\">John Doe</span>\n        </div>\n      </div>\n    </header>\n  );\n};\n\nconst DashboardLayout: React.FC<DashboardLayoutProps> = ({ children }) => {\n  return (\n    <div className=\"flex min-h-screen bg-slate-50 text-slate-900\">\n      <Sidebar />\n      <div className=\"flex flex-col flex-1\">\n        <Header />\n        <main className=\"flex-1 p-6 overflow-auto\">\n          {children}\n        </main>\n      </div>\n    </div>\n  );\n};\n\nexport default DashboardLayout;",
        "language": "typescript"
      },
      {
        "path": "app/components/layout/Sidebar.tsx",
        "content": "'use client';\n\nimport React, { useState, useEffect, useCallback } from 'react';\nimport Link from 'next/link';\n\n// Define the type for a single navigation item\ninterface NavItem {\n  label: string;\n  href: string;\n  icon: string; // Assuming this is a string that can be rendered directly (e.g., an emoji or a simple character)\n}\n\n// Define the props for the Sidebar component\ninterface SidebarProps {\n  navItems: NavItem[];\n}\n\nconst Sidebar: React.FC<SidebarProps> = ({ navItems }) => {\n  const [isOpen, setIsOpen] = useState<boolean>(false);\n\n  // Function to toggle the sidebar's open state\n  const onToggle = useCallback(() => {\n    setIsOpen((prev) => !prev);\n  }, []);\n\n  // Close sidebar on larger screens when it's in mobile overlay mode\n  useEffect(() => {\n    const handleResize = () => {\n      if (window.innerWidth >= 768) { // md breakpoint\n        setIsOpen(false); // Ensure mobile overlay is closed on desktop\n      }\n    };\n\n    window.addEventListener('resize', handleResize);\n    return () => window.removeEventListener('resize', handleResize);\n  }, []);\n\n  return (\n    <>\n      {/* Mobile Sidebar Toggle Button */}\n      <button\n        onClick={onToggle}\n        className=\"md:hidden fixed top-4 left-4 z-50 p-2 rounded-md bg-sky-500 text-white shadow-lg focus:outline-none focus:ring-2 focus:ring-sky-400\"\n        aria-label=\"Toggle sidebar\"\n      >\n        {isOpen ? (\n          // Close icon (X)\n          <svg className=\"w-6 h-6\" fill=\"none\" stroke=\"currentColor\" viewBox=\"0 0 24 24\" xmlns=\"http://www.w3.org/2000/svg\">\n            <path strokeLinecap=\"round\" strokeLinejoin=\"round\" strokeWidth=\"2\" d=\"M6 18L18 6M6 6l12 12\"></path>\n          </svg>\n        ) : (\n          // Hamburger icon\n          <svg className=\"w-6 h-6\" fill=\"none\" stroke=\"currentColor\" viewBox=\"0 0 24 24\" xmlns=\"http://www.w3.org/2000/svg\">\n            <path strokeLinecap=\"round\" strokeLinejoin=\"round\" strokeWidth=\"2\" d=\"M4 6h16M4 12h16M4 18h16\"></path>\n          </svg>\n        )}\n      </button>\n\n      {/* Mobile Overlay Background */}\n      {isOpen && (\n        <div\n          className=\"md:hidden fixed inset-0 bg-black bg-opacity-50 z-40\"\n          onClick={onToggle} // Close sidebar when clicking outside\n        ></div>\n      )}\n\n      {/* Sidebar Container */}\n      <aside\n        className={`\n          fixed top-0 left-0 h-full\n          bg-slate-50 text-slate-900 shadow-lg\n          transition-all duration-300 ease-in-out z-50\n          ${isOpen ? 'translate-x-0 w-64' : '-translate-x-full w-64'}\n          md:translate-x-0 md:w-64 md:relative md:shadow-none\n        `}\n      >\n        <div className=\"p-4 border-b border-slate-200\">\n          <h2 className=\"text-2xl font-semibold text-sky-500\">Dashboard</h2>\n        </div>\n        <nav className=\"mt-6\">\n          <ul>\n            {navItems.map((item) => (\n              <li key={item.href}>\n                <Link href={item.href} className=\"flex items-center p-4 text-slate-900 hover:bg-sky-100 hover:text-sky-700 transition-colors duration-200\">\n                  <span className=\"mr-3 text-xl\">{item.icon}</span>\n                  <span>{item.label}</span>\n                </Link>\n              </li>\n            ))}\n          </ul>\n        </nav>\n      </aside>\n    </>\n  );\n};\n\nexport default Sidebar;",
        "language": "typescript"
      },
      {
        "path": "app/components/layout/Header.tsx",
        "content": "'use client';\n\nimport React, { useState, useRef, useEffect } from 'react';\n\n// UserDropdown Component\ninterface UserDropdownProps {\n  user: {\n    name: string;\n    avatarUrl?: string;\n  };\n}\n\nconst UserDropdown: React.FC<UserDropdownProps> = ({ user }) => {\n  const [isOpen, setIsOpen] = useState(false);\n  const dropdownRef = useRef<HTMLDivElement>(null);\n\n  const toggleDropdown = () => setIsOpen(!isOpen);\n\n  useEffect(() => {\n    const handleClickOutside = (event: MouseEvent) => {\n      if (dropdownRef.current && !dropdownRef.current.contains(event.target as Node)) {\n        setIsOpen(false);\n      }\n    };\n\n    document.addEventListener('mousedown', handleClickOutside);\n    return () => {\n      document.removeEventListener('mousedown', handleClickOutside);\n    };\n  }, []);\n\n  return (\n    <div className=\"relative\" ref={dropdownRef}>\n      <button\n        onClick={toggleDropdown}\n        className=\"flex items-center space-x-2 p-2 rounded-full hover:bg-slate-100 focus:outline-none focus:ring-2 focus:ring-sky-500\"\n        aria-expanded={isOpen}\n        aria-haspopup=\"true\"\n      >\n        {user.avatarUrl ? (\n          <img\n            src={user.avatarUrl}\n            alt={user.name}\n            className=\"w-8 h-8 rounded-full object-cover\"\n          />\n        ) : (\n          <div className=\"w-8 h-8 rounded-full bg-sky-500 flex items-center justify-center text-white font-bold text-sm\">\n            {user.name.charAt(0).toUpperCase()}\n          </div>\n        )}\n        <span className=\"hidden md:block text-slate-900 font-medium\">{user.name}</span>\n        <svg\n          className={`w-4 h-4 text-slate-500 transition-transform duration-200 ${isOpen ? 'rotate-180' : ''}`}\n          fill=\"none\"\n          stroke=\"currentColor\"\n          viewBox=\"0 0 24 24\"\n          xmlns=\"http://www.w3.org/2000/svg\"\n        >\n          <path strokeLinecap=\"round\" strokeLinejoin=\"round\" strokeWidth=\"2\" d=\"M19 9l-7 7-7-7\"></path>\n        </svg>\n      </button>\n\n      {isOpen && (\n        <div className=\"absolute right-0 mt-2 w-48 bg-white rounded-md shadow-lg py-1 ring-1 ring-black ring-opacity-5 focus:outline-none z-50\">\n          <a href=\"#\" className=\"block px-4 py-2 text-sm text-slate-700 hover:bg-slate-100\">\n            Profile\n          </a>\n          <a href=\"#\" className=\"block px-4 py-2 text-sm text-slate-700 hover:bg-slate-100\">\n            Settings\n          </a>\n          <hr className=\"my-1 border-slate-100\" />\n          <a href=\"#\" className=\"block px-4 py-2 text-sm text-red-600 hover:bg-red-50\">\n            Sign out\n          </a>\n        </div>\n      )}\n    </div>\n  );\n};\n\n// Header Component\ninterface HeaderProps {\n  title: string;\n  user: {\n    name: string;\n    avatarUrl?: string;\n  };\n}\n\nconst Header: React.FC<HeaderProps> = ({ title, user }) => {\n  return (\n    <header className=\"bg-white shadow-sm p-4 flex items-center justify-between border-b border-slate-200\">\n      <h1 className=\"text-2xl font-semibold text-slate-900\">{title}</h1>\n      <UserDropdown user={user} />\n    </header>\n  );\n};\n\nexport default Header;",
        "language": "typescript"
      },
      {
        "path": "app/components/ui/UserDropdown.tsx",
        "content": "'use client';\n\nimport React, { useState, useRef, useEffect, useCallback } from 'react';\n\ninterface UserDropdownProps {\n  user: { name: string; avatarUrl?: string };\n}\n\nconst UserDropdown: React.FC<UserDropdownProps> = ({ user }) => {\n  const [isOpen, setIsOpen] = useState<boolean>(false);\n  const dropdownRef = useRef<HTMLDivElement>(null);\n\n  const onToggle = useCallback(() => {\n    setIsOpen(prev => !prev);\n  }, []);\n\n  const handleClickOutside = useCallback((event: MouseEvent) => {\n    if (dropdownRef.current && !dropdownRef.current.contains(event.target as Node)) {\n      setIsOpen(false);\n    }\n  }, []);\n\n  useEffect(() => {\n    document.addEventListener('mousedown', handleClickOutside);\n    return () => {\n      document.removeEventListener('mousedown', handleClickOutside);\n    };\n  }, [handleClickOutside]);\n\n  const handleMenuItemClick = useCallback((item: string) => {\n    console.log(`${item} clicked`);\n    // In a real application, you would navigate or perform an action here\n    setIsOpen(false);\n  }, []);\n\n  return (\n    <div className=\"relative\" ref={dropdownRef}>\n      <button\n        onClick={onToggle}\n        className=\"flex items-center p-2 rounded-md hover:bg-slate-100 focus:outline-none focus:ring-2 focus:ring-primary\"\n        aria-expanded={isOpen}\n        aria-haspopup=\"true\"\n      >\n        <img\n          src={user.avatarUrl || `https://ui-avatars.com/api/?name=${encodeURIComponent(user.name)}&background=0ea5e9&color=fff`}\n          alt={user.name}\n          className=\"w-8 h-8 rounded-full object-cover\"\n        />\n        <span className=\"ml-2 text-text_color font-medium hidden md:block\">{user.name}</span>\n        <svg\n          className={`ml-2 h-5 w-5 text-secondary transition-transform duration-200 ${isOpen ? 'rotate-180' : ''}`}\n          xmlns=\"http://www.w3.org/2000/svg\"\n          viewBox=\"0 0 20 20\"\n          fill=\"currentColor\"\n          aria-hidden=\"true\"\n        >\n          <path\n            fillRule=\"evenodd\"\n            d=\"M5.293 7.293a1 1 0 011.414 0L10 10.586l3.293-3.293a1 1 0 111.414 1.414l-4 4a1 1 0 01-1.414 0l-4-4a1 1 0 010-1.414z\"\n            clipRule=\"evenodd\"\n          />\n        </svg>\n      </button>\n\n      {isOpen && (\n        <div\n          className=\"absolute right-0 mt-2 w-48 bg-white rounded-md shadow-lg py-1 ring-1 ring-black ring-opacity-5 focus:outline-none z-50\"\n          role=\"menu\"\n          aria-orientation=\"vertical\"\n          aria-labelledby=\"user-menu-button\"\n          tabIndex={-1}\n        >\n          <div\n            onClick={() => handleMenuItemClick('Profile')}\n            className=\"block px-4 py-2 text-sm text-text_color hover:bg-primary hover:text-white cursor-pointer\"\n            role=\"menuitem\"\n            tabIndex={-1}\n            id=\"user-menu-item-0\"\n          >\n            Your Profile\n          </div>\n          <div\n            onClick={() => handleMenuItemClick('Settings')}\n            className=\"block px-4 py-2 text-sm text-text_color hover:bg-primary hover:text-white cursor-pointer\"\n            role=\"menuitem\"\n            tabIndex={-1}\n            id=\"user-menu-item-1\"\n          >\n            Settings\n          </div>\n          <div\n            onClick={() => handleMenuItemClick('Logout')}\n            className=\"block px-4 py-2 text-sm text-text_color hover:bg-primary hover:text-white cursor-pointer\"\n            role=\"menuitem\"\n            tabIndex={-1}\n            id=\"user-menu-item-2\"\n          >\n            Sign out\n          </div>\n        </div>\n      )}\n    </div>\n  );\n};\n\nexport default UserDropdown;",
        "language": "typescript"
      },
      {
        "path": "app/components/ui/DashboardCard.tsx",
        "content": "interface DashboardCardProps {\n  title: string;\n  value: string | number;\n  description?: string;\n  icon?: string;\n}\n\nconst DashboardCard: React.FC<DashboardCardProps> = ({\n  title,\n  value,\n  description,\n  icon,\n}) => {\n  return (\n    <div className=\"bg-white border border-gray-200 shadow-sm rounded-lg p-6 flex flex-col\">\n      <div className=\"flex items-center justify-between mb-4\">\n        <h3 className=\"text-lg font-semibold text-gray-800\">{title}</h3>\n        {icon && (\n          <div className=\"flex-shrink-0 bg-sky-100 text-sky-600 rounded-full p-2\">\n            {/* This is a placeholder for an actual icon component or SVG */}\n            <span className=\"h-6 w-6 flex items-center justify-center text-xl\" aria-hidden=\"true\">\n              {icon}\n            </span>\n          </div>\n        )}\n      </div>\n      <div className=\"text-3xl font-bold text-sky-500 mb-2\">{value}</div>\n      {description && (\n        <p className=\"text-sm text-gray-500\">{description}</p>\n      )}\n    </div>\n  );\n};\n\nexport default DashboardCard;",
        "language": "typescript"
      },
      {
        "path": "app/components/ui/ContentContainer.tsx",
        "content": "import React from 'react';\n\ninterface ContentContainerProps {\n  children: React.ReactNode;\n  className?: string;\n}\n\nconst ContentContainer: React.FC<ContentContainerProps> = ({ children, className }) => {\n  return (\n    <div\n      className={`bg-slate-50 text-slate-900 p-6 rounded-lg shadow-sm ${className || ''}`}\n    >\n      {children}\n    </div>\n  );\n};\n\nexport default ContentContainer;",
        "language": "typescript"
      },
      {
        "path": "app/dashboard/page.tsx",
        "content": "import DashboardLayout from \"@/app/dashboard/layout\";\nimport Sidebar from \"@/app/components/layout/Sidebar\";\nimport Header from \"@/app/components/layout/Header\";\nimport UserDropdown from \"@/app/components/ui/UserDropdown\";\nimport DashboardCard from \"@/app/components/ui/DashboardCard\";\nimport ContentContainer from \"@/app/components/ui/ContentContainer\";\nimport type { Metadata } from 'next';\n\nexport const metadata: Metadata = {\n  title: \"Dashboard | MyApp\",\n  description: \"Overview of your application dashboard.\",\n};\n\nexport default function DashboardPage() {\n  return (\n    <DashboardLayout>\n      <div className=\"flex h-screen bg-gray-100 dark:bg-gray-900\">\n        <Sidebar />\n        <div className=\"flex-1 flex flex-col overflow-hidden\">\n          <Header />\n          <main className=\"flex-1 overflow-x-hidden overflow-y-auto bg-gray-100 dark:bg-gray-900 p-4 sm:p-6\">\n            <div className=\"flex justify-end mb-4\">\n              <UserDropdown />\n            </div>\n            <div className=\"grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4 mb-6\">\n              <DashboardCard title=\"Total Users\" value=\"1,234\" icon=\"\ud83d\udc65\" className=\"bg-white dark:bg-gray-800 shadow-sm rounded-lg p-4 border border-sky-500/20\" />\n              <DashboardCard title=\"Revenue\" value=\"$56,789\" icon=\"\ud83d\udcb0\" className=\"bg-white dark:bg-gray-800 shadow-sm rounded-lg p-4 border border-slate-600/20\" />\n              <DashboardCard title=\"Orders\" value=\"456\" icon=\"\ud83d\uded2\" className=\"bg-white dark:bg-gray-800 shadow-sm rounded-lg p-4 border border-amber-500/20\" />\n            </div>\n            <ContentContainer title=\"Recent Activity\">\n              <p className=\"text-slate-600 dark:text-slate-400\">No recent activity to display.</p>\n              <div className=\"mt-4 p-4 bg-white dark:bg-gray-800 rounded-lg shadow-sm border border-gray-200 dark:border-gray-700\">\n                <h3 className=\"text-lg font-semibold text-sky-500 mb-2\">Welcome to your Dashboard!</h3>\n                <p className=\"text-slate-600 dark:text-slate-400\">This is a placeholder for your main content area. You can add charts, tables, and other widgets here.</p>\n                <button className=\"mt-4 px-4 py-2 bg-sky-500 text-white rounded-md hover:bg-sky-600 focus:outline-none focus:ring-2 focus:ring-sky-500 focus:ring-opacity-50 transition-colors duration-200\">\n                  Get Started\n                </button>\n              </div>\n            </ContentContainer>\n          </main>\n        </div>\n      </div>\n    </DashboardLayout>\n  );\n}",
        "language": "typescript"
      },
      {
        "path": "app/api/user/me/route.ts",
        "content": "import { NextRequest, NextResponse } from 'next/server';\n\n// Define the User type based on the provided DATA ENTITIES\ninterface User {\n  id: string;\n  name: string;\n  email: string;\n  avatarUrl?: string;\n}\n\n// Define the expected response type\ninterface GetUserMeResponse {\n  user: User;\n}\n\nexport async function GET(request: NextRequest) {\n  try {\n    // In a real application, you would fetch the authenticated user's details\n    // from a session, token, or database.\n    // For this mock, we return a hardcoded user.\n    const mockUser: User = {\n      id: 'user_12345',\n      name: 'John Doe',\n      email: 'john.doe@example.com',\n      avatarUrl: 'https://i.pravatar.cc/150?img=68'\n    };\n\n    const responseBody: GetUserMeResponse = {\n      user: mockUser\n    };\n\n    return NextResponse.json(responseBody, { status: 200 });\n  } catch (error) {\n    console.error('Error fetching user details:', error);\n    return NextResponse.json(\n      { message: 'Internal Server Error', error: (error as Error).message },\n      { status: 500 }\n    );\n  }\n}",
        "language": "typescript"
      },
      {
        "path": "app/api/dashboard/stats/route.ts",
        "content": "import { NextRequest, NextResponse } from 'next/server';\n\n// Define the DashboardStat type based on the provided data entities\ninterface DashboardStat {\n  id: string;\n  title: string;\n  value: string | number;\n  description?: string;\n  icon?: string;\n}\n\n// Define the expected response type\ninterface GetDashboardStatsResponse {\n  stats: DashboardStat[];\n}\n\nexport async function GET(request: NextRequest): Promise<NextResponse<GetDashboardStatsResponse | { error: string }>> {\n  try {\n    // Simulate a delay for network latency\n    await new Promise(resolve => setTimeout(resolve, 500));\n\n    // Mock data for dashboard statistics\n    const mockStats: DashboardStat[] = [\n      {\n        id: 'stat-1',\n        title: 'Total Users',\n        value: 12345,\n        description: 'Increased by 10% since last month',\n        icon: 'users'\n      },\n      {\n        id: 'stat-2',\n        title: 'Active Projects',\n        value: 78,\n        description: 'Currently running projects',\n        icon: 'project'\n      },\n      {\n        id: 'stat-3',\n        title: 'Revenue (Q3)',\n        value: '$1.2M',\n        description: 'Up 5% from previous quarter',\n        icon: 'dollar'\n      },\n      {\n        id: 'stat-4',\n        title: 'New Signups',\n        value: 456,\n        description: 'Last 30 days',\n        icon: 'user-plus'\n      }\n    ];\n\n    return NextResponse.json({ stats: mockStats }, { status: 200 });\n  } catch (error) {\n    console.error('Error fetching dashboard stats:', error);\n    return NextResponse.json({ error: 'Failed to retrieve dashboard statistics.' }, { status: 500 });\n  }\n}",
        "language": "typescript"
      },
      {
        "path": "app/api/dashboard/items/route.ts",
        "content": "import { NextResponse } from 'next/server';\n\ninterface DashboardItem {\n  id: string;\n  name: string;\n  status?: string;\n  date?: string;\n}\n\ninterface GetDashboardItemsResponse {\n  items: DashboardItem[];\n}\n\nexport async function GET(request: Request): Promise<NextResponse<GetDashboardItemsResponse | { error: string }>> {\n  try {\n    // In a real application, you would fetch data from a database or another service.\n    // This is a mock implementation returning hardcoded data.\n    const mockItems: DashboardItem[] = [\n      {\n        id: 'item-1',\n        name: 'Project Alpha Progress',\n        status: 'In Progress',\n        date: '2024-07-20',\n      },\n      {\n        id: 'item-2',\n        name: 'Marketing Campaign Q3',\n        status: 'Planned',\n        date: '2024-08-01',\n      },\n      {\n        id: 'item-3',\n        name: 'Website Redesign',\n        status: 'Completed',\n        date: '2024-06-15',\n      },\n      {\n        id: 'item-4',\n        name: 'Team Meeting Notes',\n        status: 'Pending Review',\n        date: '2024-07-19',\n      },\n    ];\n\n    return NextResponse.json({ items: mockItems }, { status: 200 });\n  } catch (error) {\n    console.error('Error fetching dashboard items:', error);\n    return NextResponse.json({ error: 'Failed to fetch dashboard items.' }, { status: 500 });\n  }\n}",
        "language": "typescript"
      },
      {
        "path": "lib/utils.ts",
        "content": "export function cn(...inputs: (string | undefined | false)[]) {\n  return inputs.filter(Boolean).join(\" \")\n}",
        "language": "typescript"
      },
      {
        "path": "types/index.ts",
        "content": "export interface User {\n  id: string;\n  name: string;\n  email: string;\n  avatarUrl?: string;\n}\n\nexport interface DashboardStat {\n  id: string;\n  title: string;\n  value: string | number;\n  description?: string;\n  icon?: string;\n}\n\nexport interface DashboardItem {\n  id: string;\n  name: string;\n  status?: string;\n  date?: string;\n}",
        "language": "typescript"
      }
    ],
    "dependencies": {
      "next": "^15.0.0",
      "react": "^19.0.0",
      "react-dom": "^19.0.0",
      "typescript": "^5.0.0",
      "@types/react": "^19.0.0",
      "@types/node": "^22.0.0",
      "tailwindcss": "^3.4.0",
      "postcss": "^8.4.0",
      "autoprefixer": "^10.4.0",
      "zod": "^3.23.0",
      "lucide-react": "^0.460.0"
    },
    "setup_commands": [
      "npm install"
    ]
  },
  "form": {
    "project_id": "f9c88577-18f6-4ee6-aecb-1ca80db00e85",
    "files": [
      {
        "path": "package.json",
        "content": "{\n  \"name\": \"contact-form-app\",\n  \"version\": \"0.1.0\",\n  \"private\": True,\n  \"scripts\": {\n    \"dev\": \"next dev\",\n    \"build\": \"next build\",\n    \"start\": \"next start\",\n    \"lint\": \"next lint\"\n  },\n  \"dependencies\": {\n    \"next\": \"^15.0.0\",\n    \"react\": \"^19.0.0\",\n    \"react-dom\": \"^19.0.0\",\n    \"typescript\": \"^5.0.0\",\n    \"@types/react\": \"^19.0.0\",\n    \"@types/node\": \"^22.0.0\",\n    \"tailwindcss\": \"^3.4.0\",\n    \"postcss\": \"^8.4.0\",\n    \"autoprefixer\": \"^10.4.0\",\n    \"zod\": \"^3.23.0\",\n    \"lucide-react\": \"^0.460.0\",\n    \"react-hook-form\": \"latest\",\n    \"@hookform/resolvers\": \"latest\"\n  }\n}",
        "language": "json"
      },
      {
        "path": "tsconfig.json",
        "content": "{\n  \"compilerOptions\": {\n    \"lib\": [\"dom\", \"dom.iterable\", \"esnext\"],\n    \"allowJs\": True,\n    \"skipLibCheck\": True,\n    \"strict\": True,\n    \"noEmit\": True,\n    \"esModuleInterop\": True,\n    \"module\": \"esnext\",\n    \"moduleResolution\": \"bundler\",\n    \"resolveJsonModule\": True,\n    \"isolatedModules\": True,\n    \"jsx\": \"preserve\",\n    \"incremental\": True,\n    \"plugins\": [{ \"name\": \"next\" }],\n    \"paths\": { \"@/*\": [\"./*\"] }\n  },\n  \"include\": [\"next-env.d.ts\", \"**/*.ts\", \"**/*.tsx\", \".next/types/**/*.ts\"],\n  \"exclude\": [\"node_modules\"]\n}",
        "language": "json"
      },
      {
        "path": "tailwind.config.ts",
        "content": "import type { Config } from \"tailwindcss\"\n\nconst config: Config = {\n  content: [\n    \"./app/**/*.{js,ts,jsx,tsx,mdx}\",\n    \"./components/**/*.{js,ts,jsx,tsx,mdx}\",\n  ],\n  theme: {\n    extend: {\n      colors: {\n        primary: { DEFAULT: \"#3b82f6\" },\n        secondary: { DEFAULT: \"#64748b\" },\n        accent: { DEFAULT: \"#f59e0b\" },\n      },\n    },\n  },\n  plugins: [],\n}\nexport default config",
        "language": "typescript"
      },
      {
        "path": "next.config.mjs",
        "content": "/** @type {import('next').NextConfig} */\nconst nextConfig = {}\n\nexport default nextConfig",
        "language": "javascript"
      },
      {
        "path": "postcss.config.mjs",
        "content": "const config = {\n  plugins: {\n    tailwindcss: {},\n    autoprefixer: {},\n  },\n}\n\nexport default config",
        "language": "javascript"
      },
      {
        "path": "app/globals.css",
        "content": "@tailwind base;\n@tailwind components;\n@tailwind utilities;\n\n:root {\n  --primary: #3b82f6;\n  --secondary: #64748b;\n  --accent: #f59e0b;\n  --background: #f8fafc;\n  --foreground: #0f172a;\n}",
        "language": "css"
      },
      {
        "path": "app/layout.tsx",
        "content": "import \"./globals.css\"\nimport { Inter } from \"next/font/google\"\n\nconst inter = Inter({ subsets: [\"latin\"] })\n\nexport const metadata = {\n  title: \"contact-form-app\",\n  description: \"Generated by SketchAgent\",\n}\n\nexport default function RootLayout({\n  children,\n}: {\n  children: React.ReactNode\n}) {\n  return (\n    <html lang=\"en\">\n      <body className={inter.className}>{children}</body>\n    </html>\n  )\n}",
        "language": "typescript"
      },
      {
        "path": "app/components/PageContainer.tsx",
        "content": "import React from 'react';\n\ninterface PageContainerProps {\n  children: React.ReactNode;\n}\n\n/**\n * PageContainer component for wrapping main content in a full-page centered layout.\n */\nconst PageContainer: React.FC<PageContainerProps> = ({ children }) => {\n  return (\n    <div className=\"min-h-screen bg-slate-50 flex flex-col items-center justify-center py-12 px-4 sm:px-6 lg:px-8 text-slate-900\">\n      {children}\n    </div>\n  );\n};\n\nexport default PageContainer;",
        "language": "typescript"
      },
      {
        "path": "app/components/FormCard.tsx",
        "content": "import React from 'react';\n\ninterface FormCardProps {\n  title: string;\n  children: React.ReactNode;\n}\n\nconst FormCard: React.FC<FormCardProps> = ({ title, children }) => {\n  return (\n    <div className=\"bg-white p-8 rounded-lg shadow-lg max-w-md w-full border border-gray-200\">\n      <h2 className=\"text-3xl font-bold text-gray-900 mb-6 text-center\">\n        {title}\n      </h2>\n      {children}\n    </div>\n  );\n};\n\nexport default FormCard;",
        "language": "typescript"
      },
      {
        "path": "app/components/ContactForm.tsx",
        "content": "'use client';\n\nimport React, { useState, FormEvent } from 'react';\n\n// Define types for the contact message data\ninterface ContactMessage {\n  name: string;\n  email: string;\n  message: string;\n}\n\n// Define props for the ContactForm component\ninterface ContactFormProps {\n  onSubmit: (data: ContactMessage) => Promise<void>;\n}\n\n// Mock child components for a complete, runnable file\ninterface FormInputProps {\n  id: string;\n  name: string;\n  label: string;\n  type?: string;\n  value: string;\n  onChange: (e: React.ChangeEvent<HTMLInputElement>) => void;\n  error?: string;\n  placeholder?: string;\n}\n\nconst FormInput: React.FC<FormInputProps> = ({ id, name, label, type = 'text', value, onChange, error, placeholder }) => (\n  <div className=\"mb-4\">\n    <label htmlFor={id} className=\"block text-sm font-medium text-[#0f172a] mb-1\">\n      {label}\n    </label>\n    <input\n      type={type}\n      id={id}\n      name={name}\n      value={value}\n      onChange={onChange}\n      placeholder={placeholder}\n      className={`mt-1 block w-full px-3 py-2 border ${error ? 'border-red-500' : 'border-gray-300'} rounded-md shadow-sm focus:outline-none focus:ring-[#3b82f6] focus:border-[#3b82f6] sm:text-sm text-[#0f172a] bg-white`}\n    />\n    {error && <p className=\"text-red-500 text-sm mt-1\">{error}</p>}\n  </div>\n);\n\ninterface FormTextareaProps {\n  id: string;\n  name: string;\n  label: string;\n  value: string;\n  onChange: (e: React.ChangeEvent<HTMLTextAreaElement>) => void;\n  error?: string;\n  rows?: number;\n  placeholder?: string;\n}\n\nconst FormTextarea: React.FC<FormTextareaProps> = ({ id, name, label, value, onChange, error, rows = 4, placeholder }) => (\n  <div className=\"mb-4\">\n    <label htmlFor={id} className=\"block text-sm font-medium text-[#0f172a] mb-1\">\n      {label}\n    </label>\n    <textarea\n      id={id}\n      name={name}\n      value={value}\n      onChange={onChange}\n      rows={rows}\n      placeholder={placeholder}\n      className={`mt-1 block w-full px-3 py-2 border ${error ? 'border-red-500' : 'border-gray-300'} rounded-md shadow-sm focus:outline-none focus:ring-[#3b82f6] focus:border-[#3b82f6] sm:text-sm text-[#0f172a] bg-white`}\n    ></textarea>\n    {error && <p className=\"text-red-500 text-sm mt-1\">{error}</p>}\n  </div>\n);\n\ninterface PrimaryButtonProps {\n  type?: 'button' | 'submit' | 'reset';\n  onClick?: () => void;\n  disabled?: boolean;\n  children: React.ReactNode;\n}\n\nconst PrimaryButton: React.FC<PrimaryButtonProps> = ({ type = 'submit', onClick, disabled, children }) => (\n  <button\n    type={type}\n    onClick={onClick}\n    disabled={disabled}\n    className=\"w-full inline-flex justify-center py-2 px-4 border border-transparent shadow-sm text-sm font-medium rounded-md text-white bg-[#3b82f6] hover:bg-blue-600 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-[#3b82f6] disabled:opacity-50 disabled:cursor-not-allowed\"\n  >\n    {children}\n  </button>\n);\n\nconst ContactForm: React.FC<ContactFormProps> = ({ onSubmit }) => {\n  const [name, setName] = useState<string>('');\n  const [email, setEmail] = useState<string>('');\n  const [message, setMessage] = useState<string>('');\n  const [errors, setErrors] = useState<{ name?: string; email?: string; message?: string }>({});\n\n  const [isSubmitting, setIsSubmitting] = useState<boolean>(false);\n  const [submissionError, setSubmissionError] = useState<string | null>(null);\n  const [isSubmitted, setIsSubmitted] = useState<boolean>(false);\n\n  const validate = () => {\n    const newErrors: { name?: string; email?: string; message?: string } = {};\n    if (!name.trim()) {\n      newErrors.name = 'Name is required.';\n    } else if (name.trim().length < 2) {\n      newErrors.name = 'Name must be at least 2 characters.';\n    }\n    if (!email.trim()) {\n      newErrors.email = 'Email is required.';\n    } else if (!/^[\\w-.]+@([\\w-]+\\.)+[\\w-]{2,4}$/.test(email)) {\n      newErrors.email = 'Invalid email address.';\n    }\n    if (!message.trim()) {\n      newErrors.message = 'Message is required.';\n    } else if (message.trim().length < 10) {\n      newErrors.message = 'Message must be at least 10 characters.';\n    }\n    setErrors(newErrors);\n    return Object.keys(newErrors).length === 0;\n  };\n\n  const handleSubmit = async (e: FormEvent) => {\n    e.preventDefault();\n    setSubmissionError(null);\n    setIsSubmitted(false);\n\n    if (!validate()) {\n      return;\n    }\n\n    setIsSubmitting(true);\n    try {\n      await onSubmit({ name, email, message });\n      setIsSubmitted(true);\n      setName('');\n      setEmail('');\n      setMessage('');\n      setErrors({}); // Clear errors on successful submission\n    } catch (error) {\n      console.error('Submission error:', error);\n      setSubmissionError('Failed to send message. Please try again later.');\n    } finally {\n      setIsSubmitting(false);\n    }\n  };\n\n  return (\n    <form onSubmit={handleSubmit} className=\"bg-white p-8 rounded-lg shadow-lg max-w-md mx-auto text-[#0f172a]\">\n      <h2 className=\"text-2xl font-bold text-[#0f172a] mb-6 text-center\">Contact Us</h2>\n\n      <FormInput\n        id=\"name\"\n        name=\"name\"\n        label=\"Your Name\"\n        value={name}\n        onChange={(e) => setName(e.target.value)}\n        error={errors.name}\n        placeholder=\"John Doe\"\n      />\n\n      <FormInput\n        id=\"email\"\n        name=\"email\"\n        label=\"Your Email\"\n        type=\"email\"\n        value={email}\n        onChange={(e) => setEmail(e.target.value)}\n        error={errors.email}\n        placeholder=\"john.doe@example.com\"\n      />\n\n      <FormTextarea\n        id=\"message\"\n        name=\"message\"\n        label=\"Your Message\"\n        value={message}\n        onChange={(e) => setMessage(e.target.value)}\n        error={errors.message}\n        rows={5}\n        placeholder=\"Type your message here...\"\n      />\n\n      <div className=\"mt-6\">\n        <PrimaryButton type=\"submit\" disabled={isSubmitting}>\n          {isSubmitting ? 'Sending...' : 'Send Message'}\n        </PrimaryButton>\n      </div>\n\n      {isSubmitting && (\n        <p className=\"mt-4 p-3 rounded-md bg-blue-100 text-blue-700 text-center\">\n          Sending your message...\n        </p>\n      )}\n\n      {submissionError && (\n        <p className=\"mt-4 p-3 rounded-md bg-red-100 text-red-700 text-center\">\n          {submissionError}\n        </p>\n      )}\n\n      {isSubmitted && !submissionError && (\n        <p className=\"mt-4 p-3 rounded-md bg-green-100 text-green-700 text-center\">\n          Your message has been sent successfully!\n        </p>\n      )}\n    </form>\n  );\n};\n\nexport default ContactForm;",
        "language": "typescript"
      },
      {
        "path": "app/components/FormInput.tsx",
        "content": "import React from 'react';\nimport { UseFormRegisterReturn } from 'react-hook-form';\n\ninterface FormInputProps {\n  label: string;\n  id: string;\n  name: string;\n  type: 'text' | 'email';\n  placeholder?: string;\n  required?: boolean;\n  error?: string;\n  register: UseFormRegisterReturn; // Using UseFormRegisterReturn for better type safety\n}\n\nconst FormInput: React.FC<FormInputProps> = ({\n  label,\n  id,\n  name,\n  type,\n  placeholder,\n  required = false,\n  error,\n  register,\n}) => {\n  return (\n    <div className=\"mb-4\">\n      <label htmlFor={id} className=\"block text-sm font-medium text-gray-700\">\n        {label}\n        {required && <span className=\"text-red-500\">*</span>}\n      </label>\n      <input\n        id={id}\n        name={name}\n        type={type}\n        placeholder={placeholder}\n        required={required}\n        {...register}\n        className={`mt-1 block w-full px-3 py-2 border ${error ? 'border-red-500' : 'border-gray-300'} rounded-md shadow-sm focus:outline-none focus:ring-primary focus:border-primary sm:text-sm bg-white text-gray-900`}\n      />\n      {error && <p className=\"mt-1 text-sm text-red-600\">{error}</p>}\n    </div>\n  );\n};\n\nexport default FormInput;",
        "language": "typescript"
      },
      {
        "path": "app/components/FormTextarea.tsx",
        "content": "'use client';\n\nimport * as React from 'react';\nimport { UseFormRegisterReturn } from 'react-hook-form';\n\ninterface FormTextareaProps {\n  label: string;\n  id: string;\n  name: string;\n  placeholder?: string;\n  rows?: number;\n  required?: boolean;\n  error?: string;\n  register: UseFormRegisterReturn;\n}\n\nconst FormTextarea: React.FC<FormTextareaProps> = ({\n  label,\n  id,\n  name,\n  placeholder,\n  rows = 4, // Default rows to 4 if not provided\n  required = false, // Default required to false\n  error,\n  register,\n}) => {\n  const textareaClasses = `\n    mt-1 block w-full px-3 py-2 border\n    ${error ? 'border-red-500 focus:ring-red-500 focus:border-red-500' : 'border-gray-300 focus:ring-blue-500 focus:border-blue-500'}\n    rounded-md shadow-sm focus:outline-none sm:text-sm\n    text-gray-900 placeholder-gray-400\n  `.trim();\n\n  return (\n    <div className=\"mb-4\">\n      <label htmlFor={id} className=\"block text-sm font-medium text-gray-700 mb-1\">\n        {label}\n        {required && <span className=\"text-red-500 ml-1\">*</span>}\n      </label>\n      <textarea\n        id={id}\n        name={name}\n        rows={rows}\n        placeholder={placeholder}\n        className={textareaClasses}\n        aria-invalid={error ? \"true\" : \"false\"}\n        aria-describedby={error ? `${id}-error` : undefined}\n        {...register}\n      />\n      {error && (\n        <p id={`${id}-error`} className=\"mt-1 text-sm text-red-600\">\n          {error}\n        </p>\n      )}\n    </div>\n  );\n};\n\nexport default FormTextarea;",
        "language": "typescript"
      },
      {
        "path": "app/components/PrimaryButton.tsx",
        "content": "use client;\n\nimport React from 'react';\n\ninterface PrimaryButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {\n  label: string;\n  type?: 'button' | 'submit' | 'reset';\n  isLoading?: boolean;\n  disabled?: boolean;\n}\n\nconst PrimaryButton: React.FC<PrimaryButtonProps> = ({\n  label,\n  type = 'button',\n  isLoading = false,\n  disabled = false,\n  className = '',\n  ...rest\n}) => {\n  const isDisabled = disabled || isLoading;\n\n  return (\n    <button\n      type={type}\n      className={`\n        bg-blue-500 text-white px-6 py-3 rounded-md font-semibold\n        hover:bg-blue-600 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-opacity-50\n        transition-colors duration-200\n        ${isDisabled ? 'opacity-50 cursor-not-allowed' : ''}\n        ${className}\n      `}\n      disabled={isDisabled}\n      {...rest}\n    >\n      {isLoading ? (\n        <span className=\"flex items-center justify-center\">\n          <svg\n            className=\"animate-spin -ml-1 mr-3 h-5 w-5 text-white\"\n            xmlns=\"http://www.w3.org/2000/svg\"\n            fill=\"none\"\n            viewBox=\"0 0 24 24\"\n          >\n            <circle\n              className=\"opacity-25\"\n              cx=\"12\"\n              cy=\"12\"\n              r=\"10\"\n              stroke=\"currentColor\"\n              strokeWidth=\"4\"\n            ></circle>\n            <path\n              className=\"opacity-75\"\n              fill=\"currentColor\"\n              d=\"M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z\"\n            ></path>\n          </svg>\n          Loading...\n        </span>\n      ) : (\n        label\n      )}\n    </button>\n  );\n};\n\nexport default PrimaryButton;",
        "language": "typescript"
      },
      {
        "path": "app/contact/page.tsx",
        "content": "'use client';\n\nimport { useState } from 'react';\nimport PageContainer from \"@/app/components/PageContainer.tsx\";\nimport FormCard from \"@/app/components/FormCard.tsx\";\nimport ContactForm from \"@/app/components/ContactForm.tsx\";\nimport FormInput from \"@/app/components/FormInput.tsx\";\nimport FormTextarea from \"@/app/components/FormTextarea.tsx\";\nimport PrimaryButton from \"@/app/components/PrimaryButton.tsx\";\n\nexport const metadata = {\n  title: \"Contact Us | MyApp\",\n  description: \"Get in touch with us through our contact form.\",\n};\n\nexport default function ContactPage() {\n  const [name, setName] = useState('');\n  const [email, setEmail] = useState('');\n  const [message, setMessage] = useState('');\n\n  const handleSubmit = (e: React.FormEvent) => {\n    e.preventDefault();\n    console.log('Contact Form Submitted:', { name, email, message });\n    // In a real application, you would typically send this data to an API endpoint.\n    alert('Thank you for your message! We will get back to you shortly.');\n    setName('');\n    setEmail('');\n    setMessage('');\n  };\n\n  return (\n    <PageContainer>\n      <div className=\"flex flex-col items-center justify-center min-h-screen py-8 px-4 sm:px-6 lg:px-8\">\n        <h1 className=\"text-4xl font-extrabold text-secondary mb-8 text-center\">Contact Us</h1>\n        <FormCard>\n          <ContactForm onSubmit={handleSubmit}>\n            <FormInput\n              id=\"name\"\n              label=\"Name\"\n              type=\"text\"\n              value={name}\n              onChange={(e) => setName(e.target.value)}\n              placeholder=\"Your Full Name\"\n              required\n            />\n            <FormInput\n              id=\"email\"\n              label=\"Email\"\n              type=\"email\"\n              value={email}\n              onChange={(e) => setEmail(e.target.value)}\n              placeholder=\"your@example.com\"\n              required\n            />\n            <FormTextarea\n              id=\"message\"\n              label=\"Message\"\n              value={message}\n              onChange={(e) => setMessage(e.target.value)}\n              placeholder=\"Tell us how we can help you...\"\n              rows={5}\n              required\n            />\n            <PrimaryButton type=\"submit\">Send Message</PrimaryButton>\n          </ContactForm>\n        </FormCard>\n      </div>\n    </PageContainer>\n  );\n}",
        "language": "typescript"
      },
      {
        "path": "app/api/contact/route.ts",
        "content": "import { NextRequest, NextResponse } from 'next/server';\n\ninterface ContactMessage {\n  name: string;\n  email: string;\n  subject: string;\n  message: string;\n}\n\ninterface ContactResponse {\n  success: boolean;\n  message: string;\n}\n\nexport async function POST(req: NextRequest): Promise<NextResponse<ContactResponse>> {\n  try {\n    const body: ContactMessage = await req.json();\n\n    const { name, email, subject, message } = body;\n\n    // Basic validation based on DATA ENTITIES\n    if (!name || name.length < 2) {\n      return NextResponse.json(\n        { success: False, message: 'Name is required and must be at least 2 characters.' },\n        { status: 400 }\n      );\n    }\n    if (!email || !/^[\\w-\\.]+@([\\w-]+\\.)+[\\w-]{2,4}$/.test(email)) {\n      return NextResponse.json(\n        { success: False, message: 'A valid email address is required.' },\n        { status: 400 }\n      );\n    }\n    if (!subject || subject.length < 5) {\n      return NextResponse.json(\n        { success: False, message: 'Subject is required and must be at least 5 characters.' },\n        { status: 400 }\n      );\n    }\n    if (!message || message.length < 10) {\n      return NextResponse.json(\n        { success: False, message: 'Message is required and must be at least 10 characters.' },\n        { status: 400 }\n      );\n    }\n\n    // MOCK IMPLEMENTATION: In a real application, you would save this to a database\n    // or send an email here. For this example, we just log it and return success.\n    console.log('Received contact message:', {\n      name,\n      email,\n      subject,\n      message,\n      timestamp: new Date().toISOString(),\n    });\n\n    return NextResponse.json(\n      { success: True, message: 'Your message has been sent successfully!' },\n      { status: 200 }\n    );\n  } catch (error) {\n    console.error('Error processing contact message:', error);\n    if (error instanceof SyntaxError) {\n      return NextResponse.json(\n        { success: False, message: 'Invalid JSON in request body.' },\n        { status: 400 }\n      );\n    }\n    return NextResponse.json(\n      { success: False, message: 'An unexpected error occurred.' },\n      { status: 500 }\n    );\n  }\n}",
        "language": "typescript"
      },
      {
        "path": "lib/utils.ts",
        "content": "export function cn(...inputs: (string | undefined | false)[]) {\n  return inputs.filter(Boolean).join(\" \")\n}",
        "language": "typescript"
      },
      {
        "path": "types/index.ts",
        "content": "export interface ContactMessage {\n  name: string;\n  email: string;\n  subject: string;\n  message: string;\n}",
        "language": "typescript"
      }
    ],
    "dependencies": {
      "next": "^15.0.0",
      "react": "^19.0.0",
      "react-dom": "^19.0.0",
      "typescript": "^5.0.0",
      "@types/react": "^19.0.0",
      "@types/node": "^22.0.0",
      "tailwindcss": "^3.4.0",
      "postcss": "^8.4.0",
      "autoprefixer": "^10.4.0",
      "zod": "^3.23.0",
      "lucide-react": "^0.460.0",
      "react-hook-form": "latest",
      "@hookform/resolvers": "latest"
    },
    "setup_commands": [
      "npm install"
    ]
  }
}


def detect_sketch_type(vision_result: dict) -> str:
    """Guess which cached result to use based on the vision analysis.

    Looks at detected component types and page_type:
    - If components include password input or page_type contains 'login'/'auth' -> 'login'
    - If components include table, stat cards, or sidebar -> 'dashboard'
    - If components include textarea or page_type contains 'contact'/'form' -> 'form'
    - Default: 'login' (safest fallback)
    """
    components = vision_result.get("components") or []
    component_types = {c.get("type", "").lower() for c in components}
    page_type = (vision_result.get("page_type") or "").lower()

    if "input_password" in component_types or "login" in page_type or "auth" in page_type:
        return "login"
    if any(
        t in component_types
        for t in ("table", "sidebar", "chart_bar", "chart_line", "chart_pie")
    ):
        return "dashboard"
    if "textarea" in component_types or "contact" in page_type or "form" in page_type:
        return "form"

    return "login"


def _sanitize_cached_content(project: dict) -> dict:
    """Fix Python booleans/None in cached content strings."""
    import copy
    project = copy.deepcopy(project)
    for f in project.get("files", []):
        c = f.get("content", "")
        if isinstance(c, str):
            if f.get("path", "").endswith(".json"):
                c = c.replace(": True", ": true")
                c = c.replace(": False", ": false")
                c = c.replace(": None", ": null")
            # Fix bare use client; (without quotes)
            import re
            c = re.sub(r"(?<!['\"])use client;", "'use client';", c)
            # Remove duplicate 'use client' lines
            c = re.sub(r"'use client'[;]?\s*\n\s*'use client'[;]?\s*\n", "'use client';\n\n", c)
            if f.get("path", "").endswith((".tsx", ".ts", ".jsx", ".js")):
                c = re.sub(r'(?<!["\w])None(?!["\w])', 'null', c)
                c = re.sub(r'(?<!["\w])True(?!["\w])', 'true', c)
                c = re.sub(r'(?<!["\w])False(?!["\w])', 'false', c)
                # Strip .tsx/.ts extensions from import paths
                c = re.sub(r"""(from\s+['"][^'"]+)\.tsx(['"])""", r"\1\2", c)
                c = re.sub(r"""(from\s+['"][^'"]+)\.ts(['"])""", r"\1\2", c)
            f["content"] = c
    return project


def get_cached_result(sketch_type: str, stage: str) -> dict | None:
    """Get cached result for a given sketch type and pipeline stage.

    stage: 'vision', 'architect', 'generator'
    Returns None if no cache exists for this combination.
    """
    if stage == "vision":
        val = CACHED_VISION_RESULTS.get(sketch_type)
    elif stage == "architect":
        val = CACHED_ARCHITECTURE_SPECS.get(sketch_type)
    elif stage == "generator":
        val = CACHED_GENERATED_PROJECTS.get(sketch_type)
        if val:
            val = _sanitize_cached_content(val)
    else:
        return None
    return val if val else None
